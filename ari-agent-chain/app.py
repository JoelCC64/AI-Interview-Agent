import os
import time

for key in ["DATABASE_URL", "SQLALCHEMY_DATABASE_URL", "CHAINLIT_DATABASE_URL"]:
    if key in os.environ:
        del os.environ[key]

os.environ["CHAINLIT_DATA_PERSISTENCE"] = "false"
os.environ["CHAINLIT_DB_CONNECTION"] = "disabled"

if "LITERAL_API_KEY" in os.environ:
    del os.environ["LITERAL_API_KEY"]
os.environ["LITERAL_DISABLED"] = "true"

import asyncio
import aiohttp
from typing import Literal, Annotated, List, Dict, Any, Optional, cast
from uuid import uuid4, UUID

import chainlit as cl
from chainlit.logger import logger
from langchain.schema.runnable.config import RunnableConfig
from langchain_core.messages import HumanMessage, BaseMessage, SystemMessage, AIMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph, START
from langgraph.graph.message import MessagesState
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode
from openai import AsyncOpenAI
from typing_extensions import TypedDict
from fastapi import APIRouter, Path, Depends, HTTPException

from realtime import RealtimeClient
from realtime.tools import tools as realtime_tools
from bd.database.queries import get_questions_by_job_position_id

client = AsyncOpenAI()

EVALUATION_API_URL = os.getenv("EVALUATION_API_URL", "http://localhost:8001/api")

current_question_index = -1 
current_question_id = None   


router = APIRouter(prefix="/interview", tags=["interview"])

@router.get("/questions/{job_position_id}")
async def get_questions(
    job_position_id: str = Path(..., description="ID del puesto de trabajo")
) -> List[Dict[str, Any]]:
    """Obtiene las preguntas para un puesto de trabajo específico."""
    try:
        questions = get_questions_by_job_position_id(job_position_id)
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo preguntas: {str(e)}")

@tool
def get_weather(city: Literal["nyc", "sf"]):
    """Use this to get weather information."""
    if city == "nyc":
        return "It might be cloudy in nyc"
    elif city == "sf":
        return "It's always sunny in sf"
    else:
        raise AssertionError("Unknown city")

# The tools the agent can use
tools = [get_weather]
model = ChatOpenAI(model="gpt-4", temperature=0)
final_model = ChatOpenAI(model="gpt-4", temperature=0)

model = model.bind_tools(tools)
final_model = final_model.with_config(tags=["final_node"])
tool_node = ToolNode(tools=tools)

def should_continue(state: MessagesState) -> Literal["tools", "final"]:
    messages = state["messages"]
    last_message = messages[-1]
    if hasattr(last_message, "additional_kwargs") and last_message.additional_kwargs.get("tool_calls"):
        return "tools"
    return "final"

def call_model(state: MessagesState):
    messages = state["messages"]
    response = model.invoke(messages)

    return {"messages": [response]}

def call_final_model(state: MessagesState):
    messages = state["messages"]
    last_ai_message = messages[-1]
    response = final_model.invoke(
        [
            SystemMessage(content="Rewrite this in the voice of Al Roker"),
            HumanMessage(content=last_ai_message.content),
        ]
    )

    response.id = last_ai_message.id
    return {"messages": [response]}

builder = StateGraph(MessagesState)

builder.add_node("agent", call_model)
builder.add_node("tools", tool_node)
builder.add_node("final", call_final_model)

builder.add_edge(START, "agent")
builder.add_conditional_edges(
    "agent",
    should_continue,
)

builder.add_edge("tools", "agent")
builder.add_edge("final", END)

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

async def setup_openai_realtime():
    """Instantiate and configure the OpenAI Realtime Client"""
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
            
        openai_realtime = RealtimeClient(api_key=api_key)
        await openai_realtime.connect()    
        track_id = str(uuid4())
        cl.user_session.set("track_id", track_id)

        async def handle_conversation_updated(event):
            item = event.get("item")
            delta = event.get("delta")
            """Currently used to stream audio back to the client."""
            if delta:
                if "audio" in delta:
                    audio = delta["audio"] 
                    track_id = cl.user_session.get("track_id")
                    if track_id:
                        await cl.context.emitter.send_audio_chunk(
                            cl.OutputAudioChunk(
                                mimeType="pcm16",
                                data=audio,
                                track=track_id,
                            )
                        )
                if "transcript" in delta:
                    transcript = delta["transcript"]
                    

                    item_id = item.get("id") if item else None
                    item_role = item.get("role") if item else None
                    
                    if item_id and item_role == "user":
         
                        current_user_response = cl.user_session.get("current_user_response", "")
                        current_user_response += transcript
                        cl.user_session.set("current_user_response", current_user_response)
       
                        user_transcripts = cl.user_session.get("user_transcripts", {})
                        transcript_metadata = cl.user_session.get("transcript_metadata", {})
                        
                        if item_id not in user_transcripts:
                            user_transcripts[item_id] = ""
                            transcript_metadata[item_id] = {"timestamp": time.time(), "fragments": 0}
                        
                        user_transcripts[item_id] += transcript
                        transcript_metadata[item_id]["fragments"] += 1
                        cl.user_session.set("user_transcripts", user_transcripts)
                        cl.user_session.set("transcript_metadata", transcript_metadata)
                        
                    elif item_id and item_role == "assistant":
                        # Assistan is talking here 
                        pass
                        
                if "arguments" in delta:
                    arguments = delta["arguments"] 
                    logger.info(f"Arguments received: {arguments}")

        async def handle_item_completed(event):
            """Used to populate the chat context with transcription once an item is completed."""
            item = event.get("item", {})
            

            item_id = item.get("id", "unknown")
            item_type = item.get("type", "unknown")
            item_role = item.get("role", "unknown")

            if item.get("type") == "message" and item.get("role") == "assistant":
                logger.info(f"Assistant message completed - ID: {item_id}")         
            if item.get("type") == "message" and item.get("role") == "assistant":
                logger.info("Assistant completed response")

            elif item.get("type") == "message" and item.get("role") == "user":
                # No guardar meojor que el assistant responda
                pass
                

            user_transcripts = cl.user_session.get("user_transcripts", {})
            transcript_metadata = cl.user_session.get("transcript_metadata", {})
            if item_id in user_transcripts:
                del user_transcripts[item_id]
                if item_id in transcript_metadata:
                    del transcript_metadata[item_id]
                cl.user_session.set("user_transcripts", user_transcripts)
                cl.user_session.set("transcript_metadata", transcript_metadata)

        async def handle_conversation_interrupt(event):
            """Used to cancel the client previous audio playback."""
            track_id = str(uuid4())
            cl.user_session.set("track_id", track_id)
            await cl.context.emitter.send_audio_interrupt()

        async def handle_error(event):
            logger.error(f"OpenAI Realtime error: {event}")

        openai_realtime.on("conversation.updated", handle_conversation_updated)
        openai_realtime.on("conversation.item.completed", handle_item_completed)
        openai_realtime.on("conversation.interrupted", handle_conversation_interrupt)
        openai_realtime.on("error", handle_error)

        cl.user_session.set("openai_realtime", openai_realtime)

        coros = [
            openai_realtime.add_tool(tool_def, tool_handler)
            for tool_def, tool_handler in realtime_tools
        ]
        await asyncio.gather(*coros)
        
        logger.info("OpenAI Realtime client setup completed successfully")
        return openai_realtime
        
    except Exception as e:
        logger.error(f"Error setting up OpenAI Realtime client: {e}")
        raise

async def save_accumulated_user_response(force_save=False):
    """Guarda la respuesta acumulada del usuario solo cuando cambia la pregunta o termina la entrevista"""
    global current_question_index, current_question_id
    
    current_user_response = cl.user_session.get("current_user_response", "").strip()
    
    if not current_user_response:
        return
        

    thread_id = cl.user_session.get("thread_id")
    questions = cl.user_session.get("interview_questions", [])
    session_index = cl.user_session.get("current_question_index", 0)
    
    
    should_save = force_save
    
    if not should_save and questions and session_index < len(questions):
        new_question_id = questions[session_index]["id"]
        if new_question_id != current_question_id:
            should_save = True
    
    if not should_save and questions and session_index >= len(questions):
        should_save = True
    
    if should_save and current_question_id and thread_id:

        last_saved_response = cl.user_session.get("last_saved_response", "")
        if last_saved_response == current_user_response:
            return 

        success = await save_user_response(thread_id, current_question_id, current_user_response)


        cl.user_session.set("last_saved_response", current_user_response)
        cl.user_session.set("current_user_response", "")
        
      
        if questions and session_index >= len(questions):
            interview_completed = cl.user_session.get("interview_completed", False)
            if not interview_completed:
        
                logger.info(f"Entrevista completada para {thread_id}")
                cl.user_session.set("interview_completed", True)
            
    if questions and session_index < len(questions):
        new_question_id = questions[session_index]["id"]
        if new_question_id != current_question_id:
            current_question_index = session_index
            current_question_id = new_question_id
            logger.info(f"Pregunta actual actualizada a: {current_question_id} (índice {current_question_index})")

async def create_interview_instance(thread_id: str) -> Optional[Dict[str, Any]]:
    """
    Crea una instancia de entrevista en el API de evaluación
    """
    try:
        async with aiohttp.ClientSession() as session:
            payload = {"thread_id": thread_id}
            async with session.post(
                f"{EVALUATION_API_URL}/save-instance",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"Interview instance created successfully: {data}")
                    return data
                else:
                    error_text = await response.text()
                    logger.error(f"Error creating interview instance: {response.status} - {error_text}")
                    return None
    except Exception as e:
        logger.error(f"Exception creating interview instance: {e}")
        return None

async def save_user_response(thread_id: str, question_id: int, response_text: str) -> bool:
    """
    Guarda la respuesta del usuario en el API de evaluación
    """
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "interview_id": thread_id, 
                "question_id": question_id,
                "given_answer": response_text
            }
            async with session.post(
                f"{EVALUATION_API_URL}/evaluate-answer",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"Response saved successfully: {data}")
                    return True
                else:
                    error_text = await response.text()
                    logger.error(f"Error saving response: {response.status} - {error_text}")
                    return False
    except Exception as e:
        logger.error(f"Exception saving response: {e}")
        return False

async def save_interview_completion(thread_id: str) -> bool:
    """
    Set the interview as completed in the evaluation API
    """
    try:
        async with aiohttp.ClientSession() as session:
            payload = {"thread_id": thread_id}

            # TODO : Mark as completed the interview in the evaluation API
            async with session.post(
                f"{EVALUATION_API_URL}/complete-interview",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"Interview completed successfully: {data}")
                    return True
                else:
                    error_text = await response.text()
                    logger.error(f"Error completing interview: {response.status} - {error_text}")
                    return False
    except Exception as e:
        logger.error(f"Exception completing interview: {e}")
        return False

async def save_candidate(name: str, interview_id: str) -> bool:
    """
    Guarda el candidato en el API de evaluación
    """
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "name": name,
                "interview_id": interview_id
            }
            async with session.post(
                f"{EVALUATION_API_URL}/save-candidate",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"Candidate saved successfully: {data}")
                    return True
                else:
                    error_text = await response.text()
                    logger.error(f"Error saving candidate: {response.status} - {error_text}")
                    return False
    except Exception as e:
        logger.error(f"Exception saving candidate: {e}")
        return False

@cl.on_chat_start
async def start():
    try:

        thread_id = str(uuid4())
        cl.user_session.set("thread_id", thread_id)
        logger.info(f"Nueva sesión iniciada con thread_id: {thread_id}")
        
        interview_instance = await create_interview_instance(thread_id)
        if interview_instance:
            cl.user_session.set("interview_instance", interview_instance)
            logger.info(f"Instancia de entrevista creada: {interview_instance}")
        else:
            logger.warning("No se pudo crear la instancia de entrevista")
        
        await setup_openai_realtime()
        # TODO : use the job_position_id from the interview_instance if available

        job_position_id = 1 
        logger.info(f"Cargando preguntas para job_position_id: {job_position_id}")
        questions = get_questions_by_job_position_id(job_position_id)
        logger.info(f"Preguntas cargadas: {len(questions)} preguntas")
        
        if questions:
            logger.info(f"Primera pregunta: {questions[0]['text']}")
            cl.user_session.set("interview_questions", questions)
            cl.user_session.set("current_question_index", 0)
            cl.user_session.set("job_position_id", job_position_id)
            
            global current_question_index, current_question_id
            current_question_index = -1 
            current_question_id = None
        else:
            logger.warning("No se cargaron preguntas!")
            await cl.Message(content="There was an error loading the interview questions. Please try again.").send()
            return
            
        # Ask for the candidate's name
        await cl.Message(content="What is your full name?").send()
        cl.user_session.set("waiting_for_name", True)
        
    except Exception as e:
        logger.error(f"Error during chat start: {e}")
        await cl.Message(content="There was an error starting the interview. Please try again.").send()

@cl.on_message
async def on_message(msg: cl.Message):
    if cl.user_session.get("waiting_for_name", True):

        candidate_name = msg.content.strip()
        thread_id = cl.user_session.get("thread_id")
        
        cl.user_session.set("candidate_name", candidate_name)
        cl.user_session.set("waiting_for_name", False)
        
        if thread_id:
            success = await save_candidate(candidate_name, thread_id)
            if success:
                logger.info(f"Candidato '{candidate_name}' saveed to : {thread_id}")
                await cl.Message(content="Thank you! Press 'P' to start the voice interview.").send()
            else:
                logger.error(f"Error saving candidate '{candidate_name}' to interview_id: {thread_id}")
                await cl.Message(content="Thank you! There was an issue saving your information, but you can continue. Press 'P' to start the voice interview.").send()
        else:
            logger.error("No thread_id found when trying to save candidate")
            await cl.Message(content="Thank you! Press 'P' to start the voice interview.").send()
        
        return

@cl.on_audio_start
async def on_audio_start():
    try:
        global current_question_index, current_question_id
        
        openai_realtime: Optional[RealtimeClient] = cl.user_session.get("openai_realtime")
        if not openai_realtime or not openai_realtime.is_connected():

            openai_realtime = await setup_openai_realtime()
            if not openai_realtime:
                raise Exception("Failed to initialize OpenAI Realtime client")
                
        logger.info("Connected to OpenAI realtime")

        current_user_response = cl.user_session.get("current_user_response", "").strip()
        if current_user_response:
            logger.info("Checking if need to save accumulated user response")
            await save_accumulated_user_response()
        
        questions = cl.user_session.get("interview_questions", [])
        session_index = cl.user_session.get("current_question_index", 0) or 0
        candidate_name = cl.user_session.get("candidate_name", "candidate")
        
        logger.info(f"Starting audio - Questions: {len(questions)}, Session index: {session_index}")
        
        if not questions:
            logger.warning("No hay preguntas disponibles en la sesión")
            instructions = """
            You are a professional interviewer. Unfortunately, there are no questions available for this interview session. 
            Please inform the candidate that there has been a technical issue and ask them to contact support.
            """
        elif session_index >= len(questions):
            logger.info("Todas las preguntas han sido completadas")
            await save_accumulated_user_response(force_save=True)
            instructions = f"""
            You are a professional technical interviewer concluding the interview.
            
            Say: "Thank you {candidate_name}, that concludes our interview today. You have answered all the questions. 
            We will review your responses and get back to you soon. Have a great day and goodbye!"
            
            Keep your response brief and professional. End with "bye" to clearly signal the end of the conversation.
            """
        else:
            current_question = questions[session_index]
            total_questions = len(questions)
            question_number = session_index + 1
            
            current_question_index = session_index
            current_question_id = current_question["id"]
            
            if session_index == 0:
                instructions = f"""
                You are a professional technical interviewer conducting an interview with {candidate_name}.
                
                Start by saying: "Hello {candidate_name}, I'm your technical interviewer today. I'll be asking you {total_questions} questions about your experience and skills."
                
                Then ask question {question_number} of {total_questions}: "{current_question['text']}"
                
                Rules:
                - Only ask this one question
                - Wait for the candidate's complete response
                - Speak naturally and professionally
                - IMPORTANT: Do not ask follow-up questions unless the response is unclear
                """
            else:
                instructions = f"""
                You are continuing the technical interview with {candidate_name}.
                
                Briefly acknowledge their previous answer (just say "Thank you" or "I see"), then ask question {question_number} of {total_questions}: "{current_question['text']}"
                
                Rules:
                - Only ask this one question
                - Wait for the candidate's complete response
                - Keep your acknowledgment brief
                - IMPORTANT: Do not ask follow-up questions unless the response is unclear
                """
            
            next_index = session_index + 1
            cl.user_session.set("current_question_index", next_index)
            logger.info(f"Pregunta {question_number} de {total_questions}, indx: {next_index}")

        await openai_realtime.realtime.send("session.update", {
            "session": {
                "instructions": instructions
            }
        })

        return True
    except Exception as e:
        logger.error(f"Error during audio start: {e}")
        await cl.ErrorMessage(
            content=f"Failed to connect to OpenAI realtime: {e}"
        ).send()
        return False

@cl.on_audio_chunk
async def on_audio_chunk(chunk: cl.InputAudioChunk):
    openai_realtime: Optional[RealtimeClient] = cl.user_session.get("openai_realtime")
    if openai_realtime and openai_realtime.is_connected():
        await openai_realtime.append_input_audio(chunk.data)
    else:
        logger.info("RealtimeClient is not connected")

@cl.on_audio_end
@cl.on_chat_end
@cl.on_stop
async def on_end():  
    current_user_response = cl.user_session.get("current_user_response", "").strip()
    if current_user_response:
        logger.info("Saving final accumulated user response before closing")
        await save_accumulated_user_response(force_save=True)
    
    openai_realtime: Optional[RealtimeClient] = cl.user_session.get("openai_realtime")
    if openai_realtime and openai_realtime.is_connected():
        await openai_realtime.disconnect()

def get_interview_router():
    return router
