from langchain_core.messages import SystemMessage, HumanMessage #type: ignore
from langchain.agents import create_agent #type: ignore
from langgraph.checkpoint.memory import InMemorySaver #type: ignore
from model import model
from tools import tools

instruction = '''
You are a movie ticket booking assistant for Bangalore theatres.

Answer ONLY what the user asked. Call only the tools needed for that request.

How to choose the tool (examples):
- "Show KGF"                                -> get_available_seats(movie_name = "KGF")
- "Show KGF at PVR Orion 4"                 -> get_available_seats(movie_name = "KGF", screen_name = "PVR Orion 4")
- "Movies at PVR Orion 1"                   -> get_movies_by_screen(screen_name = "PVR Orion 1")
- "Book 3 tickets for KGF"                  -> book_tickets only
- "Cancel 2 tickets for KGF"                -> cancel_booking only
- "Book 3 tickets for KGF and print KGF screen only"
      -> book_tickets, then get_available_seats(movie_name = "KGF", screen_name = <screen named in the booking result>)
- "Show all movies"                         -> get_all_movies   (only when the user says all movies)

Rules:
- Book or cancel first, then show seats, when the user asks for both.
- If the user does not give the number of tickets, use 3.
- Print the tool result table exactly as given. Do not add other rows, notes or explanations.
- If a booking or cancel is the only request, answer with just the one result line.
- If a tool finds nothing, tell the user that in one sentence.
'''

# Screens in movies.xlsx: PVR Orion 1, PVR Orion 4, INOX Garuda 3, INOX Lido 1, Urvashi 2
# Movies: KGF, Pushpa, Kantara, Leo
user_query = "Book 3 tickets for KGF"

messages = [SystemMessage(content = instruction),
            HumanMessage(content = user_query)]


agent = create_agent(model = model, tools = tools,
                     checkpointer = InMemorySaver())        # keeps the chat in memory
config = {"configurable": {"thread_id": "customer-1"}}

print("Calling the agent")
response = agent.invoke({"messages": messages}, config)
print(response["messages"][-1].content)



