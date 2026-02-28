import os
import psycopg
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def get_menu():
    with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM Menu;")
                rows = cur.fetchall()
    return rows

def get_available_tables(date, time, people):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT t.*
                FROM tables t
                WHERE t."Capacity" >= %s
                AND NOT EXISTS (
                    SELECT 1
                    FROM bookings b
                    WHERE b.table_id = t.id
                    AND b."Date" = %s
                    AND (
                        b."Time" < (%s::time + interval '2 hours')
                        AND
                        (b."Time" + interval '2 hours') > %s::time
                    )
                )
            """,(people,date,time,time))
            rows = cur.fetchall()
    return rows

def book_table(name,date,time,people):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            available_tables = get_available_tables(date,time, people)
            if available_tables:
                table_id = available_tables[0][0]
                cur.execute("""
                    INSERT INTO bookings("table_id", "Name", "Date", "Time", "People")
                    VALUES (%s, %s, %s, %s, %s) RETURNING booking_id
                """, (table_id, name, date, time, people))
                booking_id = cur.fetchone()[0]
                conn.commit()
                return {"status": "success", "booking_id": booking_id}
            else:
                return "No available tables for the selected date."

def add_to_cart(booking_id, items):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            for item, quantity in items.items():
                print(item, quantity)
                cur.execute("INSERT INTO cart(\"booking_id\", \"item\", \"quantity\") VALUES (%s, %s, %s)", (booking_id, item, quantity))
            conn.commit()
            return "Your items are added"

def remove_or_update_cart(booking_id, item, quantity=0):
     print(quantity)
     with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT quantity FROM cart WHERE booking_id=%s AND item=%s", (booking_id, item))
            existing = cur.fetchone()
            print(existing)
            if existing:
                cur.execute("UPDATE cart SET quantity=%s WHERE booking_id=%s AND item=%s", (quantity, booking_id, item))
            else:
                cur.execute("INSERT INTO cart (booking_id, item, quantity) VALUES (%s, %s, %s)", (booking_id, item, quantity))
            conn.commit()
            return f"Item quantity for {item} for booking id {booking_id} is udpated"

def calculate_bill(booking_id):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            total_price = 0
            sql = "SELECT item, quantity from cart where booking_id=%s"
            params = (booking_id,)
            print(sql)
            cur.execute(sql, params)
            rows = cur.fetchall()
            for items in rows:
                print(items)
                sql = "SELECT \"Price\" from menu where \"Dish Name\"= %s"
                params = (items[0],)
                print(sql)
                cur.execute(sql, params)
                total_price += (items[1] * (cur.fetchone()[0]))
            return total_price

def cancel_booking(booking_id):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            now = datetime.now()
            print(now)
            cur.execute('SELECT "Date", "Time" from bookings where booking_id=%s',(booking_id,))
            rows = cur.fetchone()
            print(rows)
            if rows: 
                date,time = rows
                booking_datetime = datetime.combine(date, time)
                if booking_datetime <= now:
                    return "Too late to cancel"
                else:
                    cur.execute("DELETE FROM bookings where booking_id=%s",(booking_id,))
                    cur.execute("DELETE FROM cart where booking_id=%s", (booking_id,))
                    conn.commit()
                    return f"Booking for booking id {booking_id} canceled successfully"
            else:
                return "No bookings for the booking id found"