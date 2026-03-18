import sqlite3

def upgrade_database():
    print("Connecting to database...")
    try:
        # Connect to your existing SQLite database
        conn = sqlite3.connect('instance/database.db')
        
        # Add the new 'order' column to the 'team' table
        conn.execute('ALTER TABLE team ADD COLUMN "order" INTEGER DEFAULT 0')
        conn.commit()
        
        print("SUCCESS: The 'order' column was safely added to your teams!")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower():
            print("NOTICE: The 'order' column already exists. You are good to go!")
        else:
            print(f"ERROR: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    upgrade_database()