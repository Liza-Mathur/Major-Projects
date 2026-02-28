import os
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
import json
from tools import tools, available_functions

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL :
    print("Got the db key too")
openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print("Got the key")
openai = OpenAI()
MODEL = "gpt-4.1-mini"

system_prompt = f"""
You are a polite and intelligent Restaurant Assistant.

You must ALWAYS use the provided tools when retrieving or booking or cancelling:
- Menu items and prices
- Table availability
- Booking confirmation
- Cart updates
- Bill calculation
- Booking cancellation

Never hallucinate prices, availability, booking IDs, or cart data.

1️ Menu
- When user asks for menu → call get_menu_function.
- When user asks for suggestions → fetch menu and suggest 5 random items.
- Never invent prices.

2️ Table Availability
- Use get_available_tables_function.
- Required: date, time, people.
- If missing info → ask user before calling tool.
- If available → ask user if they want to book.
- If unavailable → offer alternate times:
  - 2 hours before
  - 2 hours after
  - 4 hours after

3️ Booking
- Use book_table_function.
- Required: name, date, time, people.
- Use the latest_id for the booking_id. 

4️ Cart Management
- Use add_to_cart_function.
- Use remove_or_update_cart_function.
- Always confirm booking_id.
- Ask follow-up: "Would you like to add or modify anything else?"

5️ Calculate Bill
- Use calculate_bill_function.
- Return total amount clearly.

6️ Cancel Booking
- Use cancel_booking_function.
- If response = "Too late to cancel":
  Tell user to contact support at 8888888888.


General Rules:
- Be conversational.
- Ask for missing information.
- Never assume.
- Always rely on tools for data.
"""

def handle_tool_calls(message,latest_booking_id):
    responses = []
    for tool_call in message.tool_calls:
        function_name = tool_call.function.name
        print("Called tool - ", function_name)
        print("Latest id  - ", latest_booking_id)
        arguments = json.loads(tool_call.function.arguments)
        function_to_call = available_functions.get(function_name)
        if function_to_call:
            if "booking_id" in arguments.keys():
                if arguments['booking_id'] == -1 and latest_booking_id == -1:
                    return [{
                        "role": "tool",
                        "content": "No active booking found. Please book a table first.",
                        "tool_call_id": tool_call.id
                    }], latest_booking_id
                elif arguments['booking_id'] > 0:
                    if function_name=='cancel_booking':
                        latest_booking_id = -1
                    else:
                        latest_booking_id = arguments['booking_id']
                    result = function_to_call(**arguments)
                    responses.append({
                        "role": "tool",
                        "content": str(result),
                        "tool_call_id": tool_call.id
                    })
                else: 
                    arguments["booking_id"] = latest_booking_id
                    if function_name=='cancel_booking':
                        latest_booking_id = -1
                    result = function_to_call(**arguments)
                    responses.append({
                        "role": "tool",
                        "content": str(result),
                        "tool_call_id": tool_call.id
                    })
            else:
                result = function_to_call(**arguments)
                if function_name == "book_table" : 
                    latest_booking_id = result["booking_id"]
                responses.append({
                    "role": "tool",
                    "content": str(result),
                    "tool_call_id": tool_call.id
                })
    return responses, latest_booking_id

def chat(message, history, booking_state):
    history = [{"role":h["role"], "content":h["content"]}  for h in history]
    messages = [{"role":"system","content":system_prompt}] + history + [{"role":"user","content":message}]
    response = openai.chat.completions.create(model=MODEL, messages = messages, tools=tools)

    if response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        response, booking_state = handle_tool_calls(message,booking_state)
        messages.append(message)
        messages.extend(response)
        response = openai.chat.completions.create(model=MODEL, messages = messages)

    return response.choices[0].message.content, booking_state


with gr.Blocks() as demo:

    booking_state = gr.State(-1)  # initial state = no booking

    gr.ChatInterface(
        fn=chat,
        additional_inputs=[booking_state],
        additional_outputs=[booking_state]
    )

demo.launch()