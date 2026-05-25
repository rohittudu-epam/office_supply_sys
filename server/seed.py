"""Seed data script — run after services are up to populate initial data."""
import asyncio
import httpx

GATEWAY_URL = "http://localhost:8000/api"


async def seed():
    async with httpx.AsyncClient(timeout=30.0) as client:
        # 1. Register admin
        print("Registering admin...")
        resp = await client.post(f"{GATEWAY_URL}/auth/register", json={
            "username": "admin",
            "email": "admin@office.com",
            "password": "admin123",
            "role": "admin",
        })
        print(f"  Status: {resp.status_code}")
        admin_data = resp.json()
        admin_token = admin_data.get("access_token", "")

        # 2. Register employee
        print("Registering employee...")
        resp = await client.post(f"{GATEWAY_URL}/auth/register", json={
            "username": "john",
            "email": "john@office.com",
            "password": "john1234",
            "role": "employee",
        })
        print(f"  Status: {resp.status_code}")
        emp_data = resp.json()
        emp_token = emp_data.get("access_token", "")

        # 3. Add inventory items
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        items = [
            {"item_name": "Pen", "quantity": 100},
            {"item_name": "Notebook", "quantity": 50},
            {"item_name": "Stapler", "quantity": 30},
            {"item_name": "Whiteboard Marker", "quantity": 75},
            {"item_name": "Sticky Notes", "quantity": 200},
            {"item_name": "Printer Paper (Ream)", "quantity": 40},
            {"item_name": "Scissors", "quantity": 20},
            {"item_name": "Tape Dispenser", "quantity": 15},
        ]
        print("Adding inventory items...")
        for item in items:
            resp = await client.post(f"{GATEWAY_URL}/inventory/", json=item, headers=admin_headers)
            print(f"  {item['item_name']}: {resp.status_code}")

        # 4. Create sample requests
        emp_headers = {"Authorization": f"Bearer {emp_token}"}
        requests_data = [
            {"item_name": "Pen", "quantity": 5, "remarks": "For new team members"},
            {"item_name": "Notebook", "quantity": 3, "remarks": "Quarterly planning"},
            {"item_name": "Stapler", "quantity": 1},
        ]
        print("Creating supply requests...")
        for req in requests_data:
            resp = await client.post(f"{GATEWAY_URL}/requests/", json=req, headers=emp_headers)
            print(f"  {req['item_name']}: {resp.status_code}")

        print("\nSeed complete!")
        print(f"Admin login: admin / admin123")
        print(f"Employee login: john / john1234")


if __name__ == "__main__":
    asyncio.run(seed())
