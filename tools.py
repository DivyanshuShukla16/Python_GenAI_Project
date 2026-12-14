from pathlib import Path

import pandas
from langchain.tools import tool #type: ignore

MOVIES_XLSX = Path(__file__).resolve().parent / "movies.xlsx"
SHOW = ["Screen", "Movie", "Total Seats", "Booked Seats", "Available Seats"]

frame = pandas.read_excel(MOVIES_XLSX)
frame["Available Seats"] = frame["Total Seats"] - frame["Booked Seats"]


def save():
    frame["Available Seats"] = frame["Total Seats"] - frame["Booked Seats"]
    frame.to_excel(MOVIES_XLSX, index=False)


def clean_name(name):
    # the model may send "KGF movie" or "KGF Movies" -> keep only the title "KGF"
    name = name.strip()
    for word in (" movies", " movie"):
        if name.lower().endswith(word):
            name = name[:-len(word)].strip()
    return name


@tool
def get_all_movies() -> str:
    '''
    Returns the complete list of ALL movies.
    Use this ONLY when the user clearly asks for ALL movies or the full list.
    NEVER use this when the user names a movie or a screen.
    '''
    return str(sorted(frame["Movie"].unique().tolist()))


@tool
def get_movies_by_screen(screen_name: str) -> str:
    '''
    Returns the movies running at ONE screen, for example "PVR Orion 1" or "INOX Garuda 3".
    Use this when the user gives only a screen name.
    '''
    rows = frame[frame["Screen"].str.lower() == screen_name.strip().lower()]
    if rows.empty:
        return f"No screen found with the name {screen_name}"
    return rows[SHOW].to_string(index=False)


@tool
def get_available_seats(movie_name: str, screen_name: str = "") -> str:
    '''
    Returns the seats (Total, Booked, Available) of ONE specific movie, as a table.
    Use this when the user names a movie and wants to see / print / check it.
    movie_name = only the title, for example "KGF" (not "KGF movies").
    screen_name = fill this ONLY when the user asks for one screen (for example "PVR Orion 4");
    then only that single row is returned. Leave it empty to get every screen of the movie.
    '''
    rows = frame[frame["Movie"].str.lower() == clean_name(movie_name).lower()]
    if screen_name:
        rows = rows[rows["Screen"].str.lower() == screen_name.strip().lower()]
    if rows.empty:
        return "No rows found for this movie / screen"
    return rows[SHOW].to_string(index=False)


@tool
def book_tickets(movie_name: str, num_tickets: int = 3) -> str:
    '''
    Books tickets for ONE specific movie (3 tickets by default) and updates the excel sheet.
    Use this only when the user asks to book. movie_name must be only the title, for example "KGF".
    '''
    name = clean_name(movie_name)
    rows = frame[(frame["Movie"].str.lower() == name.lower())
                 & (frame["Available Seats"] >= num_tickets)]
    if rows.empty:
        return "Booking failed: movie not found or not enough seats"
    i = rows.index[0]
    frame.loc[i, "Booked Seats"] += num_tickets
    save()
    return f"Booked {num_tickets} tickets for {name} at {frame.loc[i, 'Screen']}"


@tool
def cancel_booking(movie_name: str, num_tickets: int = 3) -> str:
    '''
    Cancels booked tickets for ONE specific movie (3 tickets by default) and updates the excel sheet.
    Use this only when the user asks to cancel. movie_name must be only the title, for example "KGF".
    '''
    name = clean_name(movie_name)
    rows = frame[(frame["Movie"].str.lower() == name.lower())
                 & (frame["Booked Seats"] >= num_tickets)]
    if rows.empty:
        return "Cancel failed: no booking found"
    i = rows.index[0]
    frame.loc[i, "Booked Seats"] -= num_tickets
    save()
    return f"Cancelled {num_tickets} tickets for {name} at {frame.loc[i, 'Screen']}"


tools = [get_all_movies, get_movies_by_screen, get_available_seats, book_tickets, cancel_booking]
