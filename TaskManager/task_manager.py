import hashlib
import os

# --- Configuration & File Constants ---
USERS_FILE = "users.txt"

def get_task_file(username):
    """Returns a unique filename for each user's tasks."""
    return f"tasks_{username}.txt"

# ==========================================
# 1. USER AUTHENTICATION MODULE
# ==========================================

def register_user():
    """Handles new user registration with unique usernames and hashed passwords."""
    print("\n--- User Registration ---")
    username = input("Enter username: ").strip()
    if not username:
        print("Username cannot be empty!")
        return

    # 1. Check if the username already exists to ensure uniqueness
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            for line in f:
                # Split stored data safely
                parts = line.strip().split(",")
                if parts:
                    stored_user = parts[0]
                    if stored_user == username:
                        print("Username already exists! Please choose another one.")
                        return

    password = input("Enter a password: ").strip()
    if not password:
        print("Password cannot be empty!")
        return

    # 2. Hash the password for security using SHA-256
    # We encode the string to bytes, hash it, and convert it to a readable hex string
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    # 3. Store the credentials persistently in the file
    with open(USERS_FILE, "a") as f:
        f.write(f"{username},{hashed_password}\n")
        
    print(f"Registration successful! Welcome, {username}.")

def login_user():
    """Handles user login by validating credentials against the stored database."""
    print("\n--- User Login ---")
    
    # 1. Check if the database file even exists yet
    if not os.path.exists(USERS_FILE):
        print("No users registered yet. Please register an account first.")
        return None

    username = input("Username: ").strip()
    password = input("Password: ").strip()

    # 2. Hash the entered password so we can compare it to our stored hash
    entered_hash = hashlib.sha256(password.encode()).hexdigest()

    # 3. Read the file line-by-line to find a matching credential record
    with open(USERS_FILE, "r") as f:
        for line in f:
            # Strip newline characters and split by comma
            parts = line.strip().split(",")
            if len(parts) == 2:
                stored_user, stored_hash = parts[0], parts[1]
                
                # Check if both username and hashed password match
                if stored_user == username and stored_hash == entered_hash:
                    print(f"\nLogin successful! Welcome back, {username}.")
                    return username  # Return the username to track who is logged in

    print("Invalid username or password.")
    return None

# ==========================================
# 2. TASK MANAGEMENT MODULE
# ==========================================

def add_task(username):
    """Prompts for a description, generates a unique ID, sets status to Pending, and saves it."""
    print("\n--- Add New Task ---")
    description = input("Enter task description: ").strip()
    if not description:
        print("Task description cannot be empty.")
        return

    # 1. Load existing tasks to determine the next unique ID
    tasks = load_tasks(username)
    
    if not tasks:
        new_id = 1
    else:
        # Find the highest existing ID and add 1
        new_id = max(task['id'] for task in tasks) + 1
    
    # 2. Open the user's specific file in Append ("a") mode
    task_file = get_task_file(username)
    with open(task_file, "a") as f:
        # Save as comma-separated values
        f.write(f"{new_id},{description},Pending\n")
        
    print(f"Success! Task #{new_id} ('{description}') has been added as 'Pending'.")

def view_task(username):
    """Retrieves and displays all tasks for the logged-in user in a formatted table."""
    print("\n--- Your Tasks ---")
    
    # 1. Use our helper function to read the user's tasks
    tasks = load_tasks(username)

    # 2. Handle the edge case where the list is empty
    if not tasks:
        print("No tasks found. Your to-do list is clean!")
        return
    
    # 3. Print a clean, formatted table header
    # The formatting string '<5' means left-aligned with a width of 5 characters
    print(f"{'ID':<5} | {'Description':<70} | {'Status':<10}")
    print("-" * 52)

    # 4. Loop through and display each task row
    for task in tasks:
        print(f"{task['id']:<5} | {task['description']:<30} | {task['status']:<10}")

def save_tasks(username, tasks):
    """Helper function to completely overwrite the user's file with the updated task list."""
    task_file = get_task_file(username)
    with open(task_file, "w") as f:
        for task in tasks:
            # Save format: id,description,status
            f.write(f"{task['id']},{task['description']},{task['status']}\n")

def mark_task_completed(username):
    """Prompts the user for a Task ID and updates its status to Completed."""
    print("\n--- Mark Task as Completed ---")
    tasks = load_tasks(username)
    
    if not tasks:
        print("You have no tasks to mark as completed.")
        return

    # 1. Show the user their current tasks so they can see the IDs
    view_task(username)
    
    # 2. Safely capture the task ID input
    try:
        task_id = int(input("\nEnter the Task ID to mark as completed: "))
    except ValueError:
        print("Invalid input. Please enter a valid numerical Task ID.")
        return

    # 3. Search for the task and update it
    for task in tasks:
        if task['id'] == task_id:
            if task['status'] == "Completed":
                print(f"Task #{task_id} is already marked as Completed.")
                return
            
            # Update the status in memory
            task['status'] = "Completed"
            
            # Save the updated list back to the text file
            save_tasks(username, tasks)
            print(f"Success! Task #{task_id} has been marked as Completed.")
            return

    # If the loop finishes without returning, the ID wasn't found
    print(f"Task ID {task_id} not found.")

def delete_task(username):
    """Prompts the user for a Task ID to delete from the file."""
    tasks = load_tasks(username)
    
    if not tasks:
        print("You have no tasks to delete.")
        return
    
    # 1. Show the user their current tasks so they can see the IDs
    view_task(username)
    
    # 2. Safely capture the task ID input
    try:
        task_id = int(input("\nEnter the Task ID to delete: "))
    except ValueError:
        print("Invalid input. Please enter a valid numerical Task ID.")
        return
    
    # 3. Search for the task and update it
    for task in tasks:
        if task['id'] == task_id:
            # Remove the task dictionary from our list
            tasks.remove(task)
            
            # Save the revised list back to the text file
            save_tasks(username, tasks)
            print(f"Success! Task #{task_id} has been permanently deleted.")
            return

    # If the loop finishes without returning, the ID wasn't found
    print(f"Task ID {task_id} not found.")

def load_tasks(username):
    """Helper function to read tasks from the user's file into a list of dictionaries."""
    tasks = []
    task_file = get_task_file(username)
    
    # If the file doesn't exist yet, return an empty list
    if not os.path.exists(task_file):
        return tasks

    with open(task_file, "r") as f:
        for line in f:
            # Format in file: id,description,status
            parts = line.strip().split(",", 2)
            if len(parts) == 3:
                tasks.append({
                    "id": int(parts[0]),
                    "description": parts[1],
                    "status": parts[2]
                })
    return tasks

# ==========================================
# 3. INTERACTIVE MENU  INTERFACE
# ==========================================

def user_dashboard(username):
    print(f"\n=== Welcome to the Dashboard, {username}! ===")
    """The interactive menu once a user successfully logs in."""
    while True:
        print(f"\n=== {username}'s Task Manager ===")
        print("1. View Tasks (Coming Next!)")
        print("2. Add Task")
        print("3. Mark Task as Completed")
        print("4. Delete Task")
        print("5. Logout")
        
        choice = input("Choose an option (1-4): ").strip()
        
        if choice == '1':
            view_task(username)
        elif choice == '2':
            add_task(username)
        elif choice == '3':
            mark_task_completed(username)  
        elif choice == '4':
            delete_task(username)
        elif choice == '5':
            print(f"Logging out of {username}'s session...")
            break
        else:
            print("Invalid choice. Please select a number between 1 and 4.")

# --- Main Gateway Menu ---
def main():
    while True:
        print("\n=== WELCOME TO TASK MANAGER ===")
        print("1. Register")
        print("2. Login")
        print("3. Exit Application")
        
        choice = input("Choose an option (1-3): ").strip()
        
        if choice == '1':
            register_user()
        elif choice == '2':
            logged_in_user = login_user()
            if logged_in_user:
                user_dashboard(logged_in_user)
        elif choice == '3':
            print("Thank you for using Task Manager. Goodbye!")
            break
        else:
            print("Invalid choice. Please select 1, 2, or 3.")

if __name__ == "__main__":
    main()