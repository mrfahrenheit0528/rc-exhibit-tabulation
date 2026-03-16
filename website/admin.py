from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from functools import wraps
from .models import Program, db

admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You do not have permission to access this page.', category='error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/admin/dashboard')
@login_required
@admin_required
def dashboard():
    return render_template("admin/dashboard.html")

@admin.route('/admin/programs', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_programs():
    if request.method == 'POST':
        if 'add' in request.form:
            code = request.form.get('code')
            name = request.form.get('name')
            if not code or not name:
                flash('Code and Name are required.', category='error')
            elif Program.query.filter_by(code=code).first():
                flash('Program code already exists.', category='error')
            else:
                new_program = Program(code=code, name=name)
                db.session.add(new_program)
                db.session.commit()
                flash('Program added!', category='success')
        elif 'edit' in request.form:
            id = request.form.get('id')
            program = Program.query.get(id)
            if program:
                program.code = request.form.get('code')
                program.name = request.form.get('name')
                db.session.commit()
                flash('Program updated!', category='success')
        elif 'delete' in request.form:
            id = request.form.get('id')
            program = Program.query.get(id)
            if program:
                db.session.delete(program)
                db.session.commit()
                flash('Program deleted!', category='success')
                
    programs = Program.query.all()
    programs = Program.query.all()
    return render_template("admin/programs.html", programs=programs)

@admin.route('/admin/teams', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_teams():
    from .models import Team
    if request.method == 'POST':
        if 'add' in request.form:
            name = request.form.get('name')
            program_id = request.form.get('program_id')
            if not name or not program_id:
                flash('Name and Program are required.', category='error')
            else:
                new_team = Team(name=name, program_id=program_id)
                db.session.add(new_team)
                db.session.commit()
                flash('Team added!', category='success')
        elif 'edit' in request.form:
            id = request.form.get('id')
            team = Team.query.get(id)
            if team:
                team.name = request.form.get('name')
                team.program_id = request.form.get('program_id')
                db.session.commit()
                flash('Team updated!', category='success')
        elif 'delete' in request.form:
            id = request.form.get('id')
            team = Team.query.get(id)
            if team:
                db.session.delete(team)
                db.session.commit()
                flash('Team deleted!', category='success')
                
    # Filter Logic
    program_id = request.args.get('program_id')
    if program_id and program_id != 'all':
        teams = Team.query.filter_by(program_id=program_id).all()
    else:
        teams = Team.query.all()
        
    programs = Program.query.order_by(Program.code).all()
    
    # Convert programs to JSON-serializable format
    programs_data = [{'id': p.id, 'code': p.code, 'name': p.name} for p in programs]
    
    return render_template("admin/teams.html", teams=teams, programs=programs, programs_data=programs_data, current_filter=program_id)

@admin.route('/admin/api/teams')
@login_required
@admin_required
def api_teams():
    from flask import jsonify
    from .models import Team
    
    program_id = request.args.get('program_id')
    
    if program_id and program_id != 'all':
        teams = Team.query.filter_by(program_id=program_id).all()
    else:
        teams = Team.query.all()
    
    teams_data = []
    for team in teams:
        teams_data.append({
            'id': team.id,
            'name': team.name,
            'program_id': team.program_id,
            'program_code': team.program.code
        })
    
    return jsonify(teams_data)


@admin.route('/admin/criteria', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_criteria():
    from .models import Category, Criterion
    if request.method == 'POST':
        if 'add_category' in request.form:
            name = request.form.get('name')
            if name:
                new_category = Category(name=name)
                db.session.add(new_category)
                db.session.commit()
                flash('Category added!', category='success')
        elif 'edit_category' in request.form:
            id = request.form.get('id')
            category = Category.query.get(id)
            if category:
                category.name = request.form.get('name')
                db.session.commit()
                flash('Category updated!', category='success')
        elif 'add_criterion' in request.form:
            name = request.form.get('name')
            max_score = request.form.get('max_score')
            category_id = request.form.get('category_id')
            if name and max_score and category_id:
                new_criterion = Criterion(name=name, max_score=int(max_score), category_id=category_id)
                db.session.add(new_criterion)
                db.session.commit()
                flash('Criterion added!', category='success')
        elif 'edit_criterion' in request.form:
            id = request.form.get('id')
            criterion = Criterion.query.get(id)
            if criterion:
                criterion.name = request.form.get('name')
                criterion.max_score = int(request.form.get('max_score'))
                db.session.commit()
                flash('Criterion updated!', category='success')
        elif 'delete_category' in request.form:
            id = request.form.get('id')
            category = Category.query.get(id)
            if category:
                for c in category.criteria:
                    db.session.delete(c)
                db.session.delete(category)
                db.session.commit()
                flash('Category deleted!', category='success')
        elif 'delete_criterion' in request.form:
            id = request.form.get('id')
            criterion = Criterion.query.get(id)
            if criterion:
                db.session.delete(criterion)
                db.session.commit()
                flash('Criterion deleted!', category='success')

    categories = Category.query.all()
    categories = Category.query.all()
    return render_template("admin/criteria.html", categories=categories)

@admin.route('/admin/users', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_users():
    from .models import User, Program
    from werkzeug.security import generate_password_hash
    
    if request.method == 'POST':
        if 'add' in request.form:
            username = request.form.get('username')
            password = request.form.get('password')
            program_id = request.form.get('program_id') # Can be None for admin
            name = request.form.get('name')
            role = request.form.get('role')
            
            if not username or not password or not role or not name:
                flash('Username, Password, Name and Role are required.', category='error')
            elif User.query.filter_by(username=username).first():
                flash('Username already exists.', category='error')
            else:
                new_user = User(
                    username=username,
                    password=generate_password_hash(password, method='pbkdf2:sha256'),
                    name=name,
                    role=role,
                    program_id=program_id if role == 'panel' else None
                )
                db.session.add(new_user)
                db.session.commit()
                flash('User added!', category='success')
        elif 'edit' in request.form:
            id = request.form.get('id')
            user = User.query.get(id)
            if user:
                user.username = request.form.get('username')
                user.name = request.form.get('name')
                user.role = request.form.get('role')
                user.program_id = request.form.get('program_id') if user.role == 'panel' else None
                
                # Update password only if provided
                new_pass = request.form.get('password')
                if new_pass:
                     user.password = generate_password_hash(new_pass, method='pbkdf2:sha256')
                     
                db.session.commit()
                flash('User updated!', category='success')
        elif 'delete' in request.form:
            id = request.form.get('id')
            user = User.query.get(id)
            if user:
                if user.username == 'admin': # Prevent deleting default admin
                    flash('Cannot delete default admin account.', category='error')
                else:
                    db.session.delete(user)
                    db.session.commit()
                    flash('User deleted!', category='success')
                    
    users = User.query.all()
    programs = Program.query.all()
    users = User.query.all()
    programs = Program.query.all()
    return render_template("admin/users.html", users=users, programs=programs)

@admin.route('/admin/scoreboard')
@login_required
@admin_required
def scoreboard():
    from .models import Team, Program, Category
    programs = Program.query.order_by(Program.code).all()
    categories = Category.query.all()
    
    # We pass the categories to the template to build the tabs. 
    # The frontend will fetch the actual data immediately via API to populate all tables.
    return render_template("admin/scoreboard.html", programs=programs, categories=categories)

@admin.route('/admin/api/scoreboard')
@login_required
@admin_required
def api_scoreboard():
    from flask import jsonify
    from .models import Team, Score, Category
    
    program_id = request.args.get('program_id')
    
    if program_id and program_id != 'all':
        teams = Team.query.filter_by(program_id=program_id).all()
    else:
        teams = Team.query.all()

    categories = Category.query.all()

    team_data = []
    for team in teams:
        total = 0
        # Use string keys for JSON serialization
        cat_scores = {str(c.id): 0 for c in categories} 
        
        scores = Score.query.filter_by(team_id=team.id).all()
        for s in scores:
            total += s.score_value
            cat_id_str = str(s.criterion.category_id)
            if cat_id_str in cat_scores:
                cat_scores[cat_id_str] += s.score_value
                
        team_data.append({
            'name': team.name,
            'program': team.program.code,
            'total_score': total,
            'cat_scores': cat_scores
        })
    
    # Sort Overall Rankings
    overall_ranking = sorted(team_data, key=lambda x: x['total_score'], reverse=True)
    for i, team in enumerate(overall_ranking):
        team['rank'] = i + 1
        
    # Sort Category Rankings
    category_rankings = {}
    for cat in categories:
        cat_id_str = str(cat.id)
        sorted_cat = sorted(team_data, key=lambda x: x['cat_scores'][cat_id_str], reverse=True)
        
        cat_ranking = []
        for i, team in enumerate(sorted_cat):
            cat_ranking.append({
                'rank': i + 1,
                'name': team['name'],
                'program': team['program'],
                'score': team['cat_scores'][cat_id_str]
            })
        category_rankings[cat_id_str] = cat_ranking
        
    return jsonify({
        'overall': overall_ranking,
        'categories': category_rankings
    })

def get_local_ip():
    import socket
    try:
        # Create a dummy socket to connect to an external IP (doesn't actually connect) to get the local IP used for routing
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

@admin.route('/admin/connect')
@login_required
@admin_required
def connect_devices():
    import qrcode
    import io
    import base64
    
    # Check if qrcode is actually importable
    try:
        import qrcode
    except ImportError:
        flash("Server restart required to load new dependencies.", "error")
        return redirect(url_for('admin.dashboard'))
    
    # Determine the URL for the QR code
    # If running locally (localhost), use the LAN IP so other devices can connect
    if 'localhost' in request.host or '127.0.0.1' in request.host:
        local_ip = get_local_ip()
        url = f"http://{local_ip}:5000"
    else:
        # If running on cloud (e.g. pythonanywhere) or accessed via IP, use the current host URL
        # request.url_root gives 'http://domain.com/'
        url = request.url_root.rstrip('/')
    
    # Generate QR Code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for embedding
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return render_template("admin/connect.html", qr_code=img_str, url=url)

@admin.route('/admin/program/<int:program_id>/pdf')
@login_required
@admin_required
def generate_pdf(program_id):
    import os
    from flask import make_response, current_app
    from .models import Team, Category, Score, User
    
    # Check if fpdf is actually importable
    try:
        from fpdf import FPDF
    except ImportError:
        flash("Server restart required to load PDF dependencies.", "error")
        return redirect(url_for('admin.dashboard'))
    
    program = Program.query.get_or_404(program_id)
    teams = Team.query.filter_by(program_id=program.id).all()
    categories = Category.query.all()
    
    # Calculate scores
    rankings = []
    for team in teams:
        team_data = {
            'name': team.name,
            'category_scores': {},
            'total_score': 0
        }
        
        scores = Score.query.filter_by(team_id=team.id).all()
        for score in scores:
             # Find which category this score belongs to via Criterion
             # Optimization: This N+1 query is bad, but for small datasets ok.
             # Better: Join query. For now, keep it simple.
             cat_id = score.criterion.category_id
             team_data['category_scores'][cat_id] = team_data['category_scores'].get(cat_id, 0) + score.score_value
             team_data['total_score'] += score.score_value
        
        rankings.append(team_data)
        
    # Sort by total score
    rankings.sort(key=lambda x: x['total_score'], reverse=True)
    
    # PDF Generation
    class PDF(FPDF):
        def header(self):
            # --- CUSTOM HEADER DESIGN ---
            
            # 1. Background Image (header.png)
            header_bg = os.path.join(current_app.root_path, 'static', 'images', 'header.png')
            
            if os.path.exists(header_bg):
                # Use the PNG as background (Full width 297mm)
                self.image(header_bg, x=0, y=0, w=297, h=38)
            else:
                # Fallback to Orange Color if image missing
                self.set_fill_color(227, 82, 5)
                self.rect(0, 0, 297, 35, 'F')

            # 2. Logo (JPCS OLD.png)
            logo_path = os.path.join(current_app.root_path, 'static', 'images', 'JPCS OLD.png')
            if os.path.exists(logo_path):
                self.image(logo_path, x=12, y=4, w=25)

            # 3. Header Text (White, Times New Roman, Smaller & Higher)
            self.set_text_color(255, 255, 255)
            
            # College Name
            self.set_xy(40, 4) # Higher Y
            self.set_font('Times', '', 10) 
            self.cell(0, 5, "Camarines Sur Polytechnic Colleges", 0, 2, 'L')
            
            # Department Name
            self.set_xy(40, 9) 
            self.cell(0, 5, "College of Computer Studies", 0, 2, 'L')
            
            # Org Name (Bold & Larger)
            self.set_xy(40, 14) 
            self.set_font('Times', 'B', 13) 
            self.cell(0, 6, "Junior Philippine Computer Society", 0, 2, 'L')
            
            # Chapter Name
            self.set_xy(40, 20) 
            self.set_font('Times', 'B', 10) 
            self.cell(0, 5, "CSPC Chapter", 0, 2, 'L')

            # --- DOCUMENT TITLE (Below the orange bar) ---
            self.set_y(40) # Ensure enough space below header image
            self.set_text_color(0, 0, 0) # Reset to Black
            self.set_font('Times', 'B', 16) # Changed to Times
            self.cell(0, 10, f"{program.code} - {program.name}", 0, 1, 'C')
            
            self.set_font('Times', 'I', 11) # Changed to Times Italic
            self.cell(0, 5, 'Official Final Results', 0, 1, 'C')
            self.ln(5)
            
        def footer(self):
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
            
    pdf = PDF(orientation='L', format='A4')
    pdf.add_page()
    
    # Table Header
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(200, 200, 200)
    
    col_width_rank = 15
    col_width_name = 60
    col_width_total = 25
    
    # Dynamic columns for categories
    num_cats = len(categories)
    available_width = pdf.w - 20 - col_width_rank - col_width_name - col_width_total # 20 margin
    col_width_cat = available_width / num_cats if num_cats > 0 else 0
    
    pdf.cell(col_width_rank, 10, "Rank", 1, 0, 'C', True)
    pdf.cell(col_width_name, 10, "Team Name", 1, 0, 'C', True)
    for cat in categories:
        pdf.cell(col_width_cat, 10, cat.name, 1, 0, 'C', True)
    pdf.cell(col_width_total, 10, "Total", 1, 1, 'C', True)
    
    # Table Body
    pdf.set_font('Arial', '', 10)
    for i, rank in enumerate(rankings):
        pdf.cell(col_width_rank, 10, str(i + 1), 1, 0, 'C')
        pdf.cell(col_width_name, 10, rank['name'], 1, 0, 'L')
        for cat in categories:
            val = rank['category_scores'].get(cat.id, 0)
            pdf.cell(col_width_cat, 10, str(val), 1, 0, 'C')
        pdf.cell(col_width_total, 10, str(rank['total_score']), 1, 1, 'C')
        
    # Signatories
    pdf.ln(20)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "Certified Correct:", 0, 1, 'L')
    pdf.ln(10)
    
    # Panelists
    panelists = User.query.filter_by(role='panel', program_id=program.id).all()
    
    # Grid layout for signatures
    y_start = pdf.get_y()
    x_start = 10
    sig_width = 60
    margin = 10
    
    for i, panel in enumerate(panelists):
        x = x_start + (i % 4) * (sig_width + margin)
        y = y_start + (i // 4) * 40
        
        pdf.set_xy(x, y)
        pdf.cell(sig_width, 10, "____________________", 0, 2, 'C')
        pdf.cell(sig_width, 5, panel.name if panel.name else panel.username, 0, 2, 'C')
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(sig_width, 5, "Panel Member", 0, 2, 'C')
        pdf.set_font('Arial', 'B', 12) # Reset font
        
    # Admin (Head)
    pdf.ln(40) # Space after panels
    if pdf.get_y() > 170: pdf.add_page() # Check for page break
    
    admin_user = User.query.filter_by(role='admin').first()
    if admin_user:
        pdf.cell(0, 10, "____________________", 0, 1, 'C')
        pdf.cell(0, 5, admin_user.name if admin_user.name else "Administrator", 0, 1, 'C')
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(0, 5, "Head Tabulator", 0, 1, 'C')
        
    response = make_response(pdf.output(dest='S').encode('latin-1'))
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename={program.code}_results.pdf'
    return response
