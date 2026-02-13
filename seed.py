from website import create_app
from website.models import db, User, Program, Team, Category, Criterion, Score
from werkzeug.security import generate_password_hash
import random

app = create_app()

def seed_data():
    with app.app_context():
        print("Seeding extended data...")

        # 1. Programs (4 Programs)
        programs_data = [
            {"code": "BSCS", "name": "Bachelor of Science in Computer Science"},
            {"code": "BSIT", "name": "Bachelor of Science in Information Technology"},
            {"code": "BLIS", "name": "Bachelor of Library and Information Science"},
            {"code": "BSCpE", "name": "Bachelor of Science in Computer Engineering"},
        ]
        
        created_programs = []
        for p_data in programs_data:
            p = Program.query.filter_by(code=p_data["code"]).first()
            if not p:
                p = Program(code=p_data["code"], name=p_data["name"])
                db.session.add(p)
                print(f"Added Program: {p_data['code']}")
            created_programs.append(p)
        db.session.commit()
        
        # Refresh programs from DB to get IDs
        created_programs = Program.query.all()

        # 2. Categories (5 Categories)
        categories_data = [
            {
                "name": "Exhibit", 
                "criteria": [
                    {"name": "Visual Appeal", "max_score": 10},
                    {"name": "Interactivity", "max_score": 10}
                ]
            },
            {
                "name": "Oral Defense", 
                "criteria": [
                    {"name": "Mastery", "max_score": 20},
                    {"name": "Delivery", "max_score": 10}
                ]
            },
            {
                "name": "Documentation", 
                "criteria": [
                    {"name": "Completeness", "max_score": 15},
                    {"name": "Formatting", "max_score": 10}
                ]
            },
            {
                "name": "System Quality", 
                "criteria": [
                    {"name": "Functionality", "max_score": 20},
                    {"name": "Reliability", "max_score": 15}
                ]
            },
            {
                "name": "Innovation", 
                "criteria": [
                    {"name": "Novelty", "max_score": 15},
                    {"name": "Impact", "max_score": 15}
                ]
            }
        ]
        
        for cat_data in categories_data:
            cat = Category.query.filter_by(name=cat_data["name"]).first()
            if not cat:
                cat = Category(name=cat_data["name"])
                db.session.add(cat)
                db.session.commit() # Commit to get ID
                
                for c_data in cat_data["criteria"]:
                    if not Criterion.query.filter_by(name=c_data["name"], category_id=cat.id).first():
                        c = Criterion(name=c_data["name"], max_score=c_data["max_score"], category_id=cat.id)
                        db.session.add(c)
                print(f"Added Category: {cat_data['name']}")
        db.session.commit()

        # 3. Teams (10 Teams)
        team_names = [
            "Tech Innovators", "Code Wizards", "Info Seekers", "AI Pioneers",
            "Logic Masters", "Cyber Sentinels", "Data Miners", "Cloud Walkers",
            "Pixel Artists", "Network Ninjas"
        ]
        
        for i, name in enumerate(team_names):
            if not Team.query.filter_by(name=name).first():
                # Correctly assigning to created_programs using valid indices
                # 4 programs, index 0-3. i % 4 will cycle 0,1,2,3.
                prog = created_programs[i % len(created_programs)]
                t = Team(name=name, program_id=prog.id)
                db.session.add(t)
                print(f"Added Team: {name} ({prog.code})")
        db.session.commit()

        # 4. Users (Admin + 3 Panels per Program)
        # Admin
        if not User.query.filter_by(username="admin").first():
            admin = User(
                username="admin",
                password=generate_password_hash("admin123", method='pbkdf2:sha256'),
                name="System Administrator",
                role="admin"
            )
            db.session.add(admin)
            print("Added User: admin")
            
        # Panels (3 per program * 4 programs = 12 panels)
        # Naming convention: panel_{program}_{1-3}
        for prog in created_programs:
            for i in range(1, 4):
                username = f"panel_{prog.code.lower()}_{i}"
                if not User.query.filter_by(username=username).first():
                    panel = User(
                        username=username,
                        password=generate_password_hash("panel123", method='pbkdf2:sha256'),
                        name=f"Panel {i} - {prog.code}",
                        role="panel",
                        program_id=prog.id
                    )
                    db.session.add(panel)
                    print(f"Added User: {username}")
                
        db.session.commit()
        print("Extended seeding complete!")

if __name__ == "__main__":
    seed_data()
