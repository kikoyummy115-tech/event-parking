
from extension import db
from app.models.expert_model import Category, Knowledge
from run import app

knowledge_data = [
    {
        "category": "Event Management",
        "title": "How to Create an Event",
        "content": (
            "To create an event, log into your account and navigate "
            "to the event creation page. Enter the event title, "
            "description, date, location, capacity, and registration "
            "details. Review the information and publish the event."
        ),
        "keywords": "create event, new event, publish event, event setup"
    },
    {
        "category": "Event Management",
        "title": "How to Edit an Event",
        "content": (
            "Event organizers can edit their event details from "
            "the event management dashboard. Select the event, "
            "update its information, and save the changes. Notify "
            "registered attendees when important details change."
        ),
        "keywords": "edit event, update event, change event details"
    },
    {
        "category": "Event Management",
        "title": "How to Cancel an Event",
        "content": (
            "Organizers should open their event dashboard, select "
            "the event, and cancel it if cancellation is supported. "
            "Inform registered attendees about the cancellation "
            "and explain any refund or rescheduling procedures."
        ),
        "keywords": "cancel event, event cancellation, event postponed"
    },
    {
        "category": "Parking",
        "title": "How to Find Event Parking",
        "content": (
            "Visitors can explore available parking locations "
            "associated with an event. Review the parking location, "
            "capacity, price, and distance from the venue before "
            "choosing a suitable parking area."
        ),
        "keywords": "find parking, event parking, parking location, car park"
    },
    {
        "category": "Parking",
        "title": "How to Reserve a Parking Space",
        "content": (
            "To reserve parking, select an available parking area, "
            "choose your parking time, and complete the reservation "
            "process. Review the reservation confirmation and "
            "follow the parking provider's arrival instructions."
        ),
        "keywords": "reserve parking, book parking, parking booking, parking space"
    },
    {
        "category": "Parking",
        "title": "What to Do When Parking Is Full",
        "content": (
            "If a parking area is full, check nearby parking "
            "locations or alternative parking facilities. Consider "
            "public transportation, ride-sharing, or arriving "
            "earlier when appropriate."
        ),
        "keywords": "parking full, unavailable parking, alternative parking"
    },
    {
        "category": "Registration",
        "title": "How to Register for an Event",
        "content": (
            "Open the event details page, review the event "
            "information, and select the registration option. "
            "Provide the required attendee information and "
            "complete any confirmation steps."
        ),
        "keywords": "register event, event registration, attendee signup"
    },
    {
        "category": "Registration",
        "title": "How to Cancel an Event Registration",
        "content": (
            "Check your registration confirmation or attendee "
            "account for cancellation options. Follow the event "
            "organizer's cancellation policy. Refund eligibility "
            "depends on the event's terms and conditions."
        ),
        "keywords": "cancel registration, unregister, event ticket cancellation"
    },
    {
        "category": "Registration",
        "title": "How to Check Event Registration Status",
        "content": (
            "Sign into your account and open your registrations "
            "or bookings section. Select the event to review "
            "your registration status and confirmation details."
        ),
        "keywords": "registration status, booking status, event confirmation"
    },
    {
        "category": "Vendors",
        "title": "How to Become an Event Vendor",
        "content": (
            "Interested vendors should review the event's vendor "
            "requirements, application deadlines, available booth "
            "spaces, and fees. Submit the application and wait "
            "for organizer approval before preparing to participate."
        ),
        "keywords": "vendor application, become vendor, vendor registration"
    },
    {
        "category": "Vendors",
        "title": "How to Manage a Vendor Booth",
        "content": (
            "Vendors should confirm their booth location, setup "
            "schedule, equipment requirements, electricity access, "
            "and event rules. Arrive before the setup deadline "
            "and maintain a clean and safe booth."
        ),
        "keywords": "vendor booth, booth management, booth setup, vendor"
    },
    {
        "category": "Volunteers",
        "title": "How to Become an Event Volunteer",
        "content": (
            "Find an event accepting volunteers, review its "
            "requirements, and submit a volunteer application. "
            "After approval, confirm your assigned role, "
            "schedule, meeting location, and training instructions."
        ),
        "keywords": "volunteer, volunteer registration, join event volunteer"
    },
    {
        "category": "Volunteers",
        "title": "Volunteer Responsibilities",
        "content": (
            "Volunteers may help with attendee registration, "
            "directions, crowd assistance, event setup, and "
            "general coordination. Follow organizer instructions "
            "and report safety concerns to the event supervisor."
        ),
        "keywords": "volunteer duties, responsibilities, event assistance"
    },
    {
        "category": "Account Support",
        "title": "How to Create an Account",
        "content": (
            "Open the registration page, enter the required "
            "personal information, create a secure password, "
            "and complete any email verification steps. "
            "Use your account to manage event activities."
        ),
        "keywords": "create account, sign up, register account"
    },
    {
        "category": "Account Support",
        "title": "How to Reset a Forgotten Password",
        "content": (
            "Select the forgot password option on the login page. "
            "Enter your registered email address and follow the "
            "password reset instructions. Choose a new strong "
            "password and keep it confidential."
        ),
        "keywords": "forgot password, reset password, login problem"
    },
    {
        "category": "Event Safety",
        "title": "What to Do During an Event Emergency",
        "content": (
            "Follow instructions from event security and "
            "emergency personnel. Move toward designated exits "
            "when instructed, avoid blocking emergency routes, "
            "and contact local emergency services when necessary."
        ),
        "keywords": "emergency, event safety, evacuation, security"
    },
    {
        "category": "Event Management",
        "title": "How to Contact an Event Organizer",
        "content": (
            "Visit the event details page and look for the "
            "organizer contact information. Use the available "
            "email, telephone, or messaging options to ask "
            "questions about schedules, registration, or "
            "event participation."
        ),
        "keywords": "contact organizer, event support, event questions"
    },
    {
        "category": "Parking",
        "title": "Parking Reservation Payment Problems",
        "content": (
            "If a parking payment fails, verify your payment "
            "details and check whether the transaction was "
            "completed. Avoid repeated payments until you "
            "confirm the status. Contact the parking provider "
            "or support team if the issue persists."
        ),
        "keywords": "parking payment, payment failed, booking payment"
    },
]


def seed_knowledge():
    with app.app_context():
        created = 0

        for item in knowledge_data:
            category = Category.query.filter_by(
                name=item["category"]
            ).first()

            if category is None:
                category = Category(name=item["category"])
                db.session.add(category)
                db.session.flush()

            existing = Knowledge.query.filter_by(
                title=item["title"],
                category_id=category.id
            ).first()

            if existing:
                continue

            knowledge = Knowledge(
                title=item["title"],
                content=item["content"],
                keywords=item["keywords"],
                category_id=category.id
            )

            db.session.add(knowledge)
            created += 1

        db.session.commit()

        print(f"Knowledge seeding complete. Created {created} records.")


if __name__ == "__main__":
    seed_knowledge()
