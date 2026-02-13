from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from functools import wraps
from .models import Team, Category, Criterion, Score, db

panel = Blueprint('panel', __name__)

def panel_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'panel':
            flash('You do not have permission to access this page.', category='error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@panel.route('/panel/dashboard')
@login_required
@panel_required
def dashboard():
    # Show teams in panel's program
    teams = Team.query.filter_by(program_id=current_user.program_id).all()
    
    # Check which teams are already scored by this panel
    scored_teams = []
    for team in teams:
        # Check if any score exists for this team by this panel
        # A more robust check might be if ALL criteria are scored, but simplistic check is if ANY score exists
        has_score = Score.query.filter_by(team_id=team.id, panel_id=current_user.id).first()
        scored_teams.append({
            'team': team,
            'has_scored': True if has_score else False
        })
        
    return render_template("panel/dashboard.html", scored_teams=scored_teams)

@panel.route('/panel/score/<int:team_id>', methods=['GET', 'POST'])
@login_required
@panel_required
def score_team(team_id):
    team = Team.query.get_or_404(team_id)
    
    # Verify team belongs to panel's program
    if team.program_id != current_user.program_id:
        flash('You can only score teams in your assigned program.', category='error')
        return redirect(url_for('panel.dashboard'))
        
    categories = Category.query.all()
    
    if request.method == 'POST':
        # Process scores
        try:
            for category in categories:
                for criterion in category.criteria:
                    input_name = f'score_{criterion.id}'
                    score_val = request.form.get(input_name)
                    if score_val:
                        # Check if score exists to update or create new
                        existing_score = Score.query.filter_by(
                            team_id=team.id,
                            criterion_id=criterion.id,
                            panel_id=current_user.id
                        ).first()
                        
                        if existing_score:
                            existing_score.score_value = int(score_val)
                        else:
                            new_score = Score(
                                score_value=int(score_val),
                                team_id=team.id,
                                criterion_id=criterion.id,
                                panel_id=current_user.id
                            )
                            db.session.add(new_score)
            
            db.session.commit()
            flash('Scores submitted successfully!', category='success')
            return redirect(url_for('panel.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error submitting scores: {str(e)}', category='error')

    # Pre-fill existing scores if any
    existing_scores = {}
    scores_query = Score.query.filter_by(team_id=team.id, panel_id=current_user.id).all()
    for s in scores_query:
        existing_scores[s.criterion_id] = s.score_value

    return render_template("panel/scoring_sheet.html", team=team, categories=categories, existing_scores=existing_scores)
