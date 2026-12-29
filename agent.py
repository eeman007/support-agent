import csv
import os
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from groq import Groq

load_dotenv(Path(__file__).with_name(".env"), override=True, encoding="utf-8-sig")
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL")
FOLDER = Path(__file__).parent

ROUTES = ["PRICE", "POLICY", "TRACK", "HUMAN", "OTHER"]

PROMPT = """You route messages for a clothing store app.
Messages may be in English or Roman Urdu.
Reply with one word only:
PRICE - asks the price of a product
POLICY - asks about delivery, returns or payment rules
TRACK - asks where their order is
HUMAN - wants a refund or order change, complains, asks more than one thing, or you are unsure
OTHER - not related to the store"""


def route(message):
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": message},
        ],
    )
    answer = (response.choices[0].message.content or "").strip().upper()
    return answer if answer in ROUTES else "HUMAN"


def read_csv(name):
    with open(FOLDER / name, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def simplify(text):
    return text.lower().replace("-", "").replace(" ", "")


def price_answer(message):
    products = read_csv("products.csv")
    found = [p for p in products if simplify(p["name"]) in simplify(message)]
    if found:
        return "\n".join(f"{p['name']}: Rs {p['price']}" for p in found)
    names = ", ".join(p["name"] for p in products)
    return f"Which product? We have: {names}. Please ask again with the name."


def policy_answer(message):
    policy = (FOLDER / "policy.txt").read_text(encoding="utf-8-sig")
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": "Answer only from this policy. If the customer writes in Roman Urdu, "
             "reply in Roman Urdu using English letters only; never use Hindi or Urdu script. "
             "If they write in English, reply in English. Use 1-2 sentences. If the answer is not in it, say a team member will confirm.\n\n" + policy},
            {"role": "user", "content": message},
        ],
    )
    return response.choices[0].message.content


def tracking_agent(order_id, phone):
    for order in read_csv("orders.csv"):
        if order["order_id"] == order_id and order["phone"] == phone:
            return f"Order {order_id} status: {order['status']}"
    return "No order found. Please check the order ID and phone number."


TICKETS = FOLDER / "tickets.csv"
FIELDS = ["id", "time", "phone", "message"]


def save_ticket(message):
    is_new = not TICKETS.exists()
    ticket_id = uuid4().hex[:6]
    with open(TICKETS, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow({"id": ticket_id, "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                         "phone": "", "message": message})
    return ticket_id


def add_phone(ticket_id, phone):
    rows = read_csv("tickets.csv")
    for row in rows:
        if row["id"] == ticket_id:
            row["phone"] = phone
    with open(TICKETS, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def hand_to_human(message):
    save_ticket(message)
    return "I have passed your message to our team. They will contact you soon."


def reply(message, choice=None):
    choice = choice or route(message)
    if choice == "PRICE":
        return price_answer(message)
    if choice == "POLICY":
        return policy_answer(message)
    if choice == "TRACK":
        order_id = input("Agent: Order ID? ").strip()
        phone = input("Agent: Phone number? ").strip()
        return tracking_agent(order_id, phone)
    if choice == "HUMAN":
        return hand_to_human(message)
    return "Sorry, I can only help with our products, policies and orders."


if __name__ == "__main__":
    print("Type a message (or 'exit' to stop)")
    while True:
        message = input("\nCustomer: ").strip()
        if message.lower() == "exit":
            break
        if message:
            print("Agent:", reply(message))
