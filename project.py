# ========================================================
# Project: PeerLink - Study Partner Matcher (Milestone 1)
# Batch: B-60 | Course: 2026CSAE100
# ========================================================

# Hardcoded student database using basic dictionaries and lists
students = [
    {
        "id": "S101",
        "name": "Aman",
        "strong": ["Python", "Maths"],
        "weak": ["Data Structures", "Electronics"],
        "slots": ["Mon_16", "Tue_18", "Sat_10"]
    },
    {
        "id": "S102",
        "name": "Abhayjeet",
        "strong": ["Data Structures", "Web Dev"],
        "weak": ["Python", "Physics"],
        "slots": ["Tue_18", "Sat_10", "Sun_11"]
    },
    {
        "id": "S103",
        "name": "Manendra",
        "strong": ["Electronics", "Physics"],
        "weak": ["Maths"],
        "slots": ["Mon_16", "Wed_14"]
    },
    {
        "id": "S104",
        "name": "Rohan",
        "strong": ["Maths"],
        "weak": ["Web Dev"],
        "slots": ["Fri_17", "Sun_14"]
    }
]


# Function 1: Display all registered students
def show_all_students():
    print("\n--- Registered Students ---")
    for s in students:
        print("ID:", s["id"], "| Name:", s["name"])
        print("   Strong subjects:", s["strong"])
        print("   Needs help in  :", s["weak"])
        print("   Free time slots:", s["slots"])
    print("---------------------------\n")


# Function 2: The Core Working Feature (Matching + Slot Conflict Detection)
def find_study_partner():
    user_id = input("Enter your Student ID (e.g., S101): ")
    
    # Step 1: Find the target student in the list
    current_student = None
    for s in students:
        if s["id"] == user_id:
            current_student = s
            break
            
    if current_student == None:
        print("Error: Student ID not found in database!")
        return

    print("\nSearching matches for:", current_student["name"])
    print("=" * 45)

    found_any_match = False

    # Step 2: Compare target student with every other student
    for peer in students:
        # Don't match the student with themselves
        if peer["id"] == user_id:
            continue

        score = 0
        common_subjects = []

        # Check if the peer can help the current student
        for subject in current_student["weak"]:
            if subject in peer["strong"]:
                score = score + 35
                common_subjects.append(peer["name"] + " teaches " + subject)

        # Check if the current student can help the peer
        for subject in current_student["strong"]:
            if subject in peer["weak"]:
                score = score + 35
                common_subjects.append(current_student["name"] + " teaches " + subject)

        # Step 3: Check for common free time slots
        common_slots = []
        for slot in current_student["slots"]:
            if slot in peer["slots"]:
                common_slots.append(slot)
                score = score + 15

        # Cap score at 100 max
        if score > 100:
            score = 100

        # Step 4: Display match if there is any academic compatibility
        if score > 0:
            found_any_match = True
            print("Match Found: " + peer["name"] + " (" + peer["id"] + ")")
            print("Compatibility Score: " + str(score) + "%")
            print("Subject Exchange   : " + str(common_subjects))
            
            if len(common_slots) > 0:
                print("Mutual Free Slots  : " + str(common_slots))
            else:
                print("Mutual Free Slots  : None (Schedule Conflict!)")
            print("-" * 45)

    if found_any_match == False:
        print("No compatible study partners found.")


# Main Menu Loop
while True:
    print("\n==== PEER STUDY MATCHER MENU ====")
    print("1. View All Students")
    print("2. Find a Study Partner (Working Feature)")
    print("3. Exit")
    
    choice = input("Enter your choice (1-3): ")
    
    if choice == "1":
        show_all_students()
    elif choice == "2":
        find_study_partner()
    elif choice == "3":
        print("Exiting program. Goodbye!")
        break
    else:
        print("Invalid choice, please enter 1, 2, or 3.")