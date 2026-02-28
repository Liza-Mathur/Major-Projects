from db import (
    get_menu,
    get_available_tables,
    book_table,
    add_to_cart,
    remove_or_update_cart,
    calculate_bill,
    cancel_booking
)

get_menu_function = {
    "name": "get_menu",
    "description":"Retrieve all available dishes from the restaurant menu along with their prices.",
    "parameters": {
        "type": "object",
        "properties": {},
        "required": []
    }
}
get_available_tables_function = {
    "name": "get_available_tables",
    "description":"Retrieve available tables for a given date and time with capacity greater than or equal to the specified number of people. Tables booked within a 2-hour overlapping window should not be returned.",
    "parameters":{
        "type":"object",
        "properties":{
            "date":{
                "type": "string",
                "description": "Date in YYYY-MM-DD format"
            },
            "time": {
                "type": "string",
                "description": "Time in HH:MM:SS format (24-hour format)"
            },
            "people":{
                "type":"integer",
                "description":"Number of people for table booking"
            }
        },
        "required": ["date", "time", "people"]
    }
}
book_table_function = {
    "name": "book_table",
    "description":"Book a table for a specific date and time with name and number of people. Returns booking_id",
    "parameters":{
        "type":"object",
        "properties":{
            "name":{
                "type": "string",
                "description": "Name of the person for booking the table."
            },
            "date":{
                "type": "string",
                "description": "Date in YYYY-MM-DD format"
            },
            "time": {
                "type": "string",
                "description": "Time in HH:MM:SS format (24-hour format)"
            },
            "people":{
                "type":"integer",
                "description":"Number of people for table booking"
            }
        },
        "required": ["name","date", "time", "people"]
    }
}
add_to_cart_function = {
    "name": "add_to_cart",
    "description": "Adds items to the cart for a specific booking. Items should be a dictionary where keys are dish names and values are quantities.",
    "parameters": {
        "type": "object",
        "properties": {
            "booking_id": {
                "type": "integer",
                "description": "Booking ID for the reservation",
                "default": -1
            },
            "items": {
                "type": "object",
                "description": "Dictionary where keys are dish names and values are quantities",
                "additionalProperties": {
                    "type": "integer",
                    "description": "Quantity of the dish"
                }
            }
        },
        "required": ["booking_id", "items"]
    }
}
remove_from_cart_function = {
    "name": "remove_or_update_cart",
    "description": "Updates items from cart for booking id to a specific quantity. If quantity of item is not given as parameter then it's quantity changes to 0",
    "parameters": {
        "type": "object",
        "properties": {
            "booking_id": {
                "type": "integer",
                "description": "Booking ID for the reservation",
                "default": -1
            },
            "item": {
                "type": "string",
                "description": "Item name for which quantity is to be altered or item name which has to be removed"
            },
            "quantity": {
                "type": "integer",
                "description": "New quantity for the item. If not specified, then item quantity will default to 0. (Optional)"
            }
        },
        "required": ["booking_id", "item"]
    }
}

calculate_bill_function = {
    "name":"calculate_bill",
    "description":"Calculates bill using booking id, gets items from cart and adds amount from menu to return the bill amount",
    "parameters":{
        "type":"object",
        "properties":{
            "booking_id":{
                "type":"integer",
                "description":"Booking id for calculating bill",
                "default": -1
            }
        },
        "required":["booking_id"]
    }
}

cancel_booking_function= {
    "name":"cancel_booking",
    "description":"Cancels booking using booking id. Removes cart items and booked table. Returns error if user tries to cancel booking after the booked date and time. Bookings can be cancelled only before the booked date and time. ",
    "parameters":{
        "type":"object",
        "properties":{
            "booking_id":{
                "type":"integer",
                "description":"Booking id for cancellation",
                "default": -1
            }
        },
        "required":["booking_id"]
    }
}

tools = [{"type": "function", "function": get_menu_function},
         {"type": "function", "function": get_available_tables_function},
         {"type": "function", "function": book_table_function},
         {"type": "function", "function": add_to_cart_function},
         {"type": "function", "function": remove_from_cart_function},
         {"type": "function", "function": calculate_bill_function},
         {"type": "function", "function": cancel_booking_function}
        ]

available_functions = {"get_menu" : get_menu,
                      "get_available_tables" : get_available_tables,
                       "book_table" : book_table,
                       "add_to_cart" : add_to_cart,
                       "remove_or_update_cart" : remove_or_update_cart,
                       "calculate_bill" : calculate_bill,
                       "cancel_booking" : cancel_booking
                      }