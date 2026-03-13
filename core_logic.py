import string
import random

def generate_ticket_number():
    return "TCKT-" + ''.join(random.choices(string.digits, k=7))

def book_ticket_logic(flights, passengers,
                      airline, cls,
                      passenger_name, age, gender, from_city, to_city):

    if flights[airline][cls] <= 0:
        return False, "No seats available"

    ticket = generate_ticket_number()
    flights[airline][cls] -= 1

    passenger = [
        ticket, passenger_name, age, gender,
        airline, cls, from_city, to_city
    ]
    passengers.append(passenger)

    return True, passenger

def cancel_ticket_logic(flights, passengers, ticket):
    for p in passengers:
        if p[0] == ticket:
            flights[p[5]][p[6]] += 1   # airline, class
            passengers.remove(p)
            return True, p
    return False, None

