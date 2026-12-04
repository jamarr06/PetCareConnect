# PetCareConnect

## Project Description
PetCareConnect is a pet care scheduling and database management system developed for CSCI 4333 at the University of Texas Rio Grande Valley.

## Features
- Client registration and login
- Pet registration and management
- Service and provider selection
- Appointment scheduling and cancellation
- Provider availability validation
- Double-booking prevention
- Password hashing

## Technologies Used
- Python
- Flask
- MariaDB
- HTML, CSS, and JavaScript
- MySQL Connector/Python

## Installation Instructions
1. Download or clone this repository.
2. Install Python and MariaDB.
3. Open the project folder in Visual Studio Code.
4. Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

5. Open MariaDB using an administrator account and execute petcareconnect.sql, followed by sample_data.sql.
6. Create the database application account:

```sql
CREATE USER 'petcare_user'@'localhost' IDENTIFIED BY 'your_chosen_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON petcareconnect.* TO 'petcare_user'@'localhost';
```

7. Start the application:

```bash
python app.py
```

8. Enter the database password you created when prompted.
9. Open http://127.0.0.1:5000/ in your browser.
10. Register a new client account to test the application.

## Group Members
- Jamari Ramos (Group Captain)
- Daniella Rangel
- Andrea Leal
- Jennifer Martinez

## University
University of Texas Rio Grande Valley
CSCI 4333 - Database Design and Implementation
Fall 2026
