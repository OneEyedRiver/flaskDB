from flask import Flask, render_template, redirect, flash, request, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from datetime import datetime
from sqlalchemy import or_
from flask_sqlalchemy import SQLAlchemy
from wtforms.validators import DataRequired
app= Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///users.db'
app.config['SECRET_KEY']='susi'

db= SQLAlchemy(app)

class Users(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(50), nullable=False)
    email=db.Column(db.String(50), nullable=False, unique=True)
    date_added=db.Column(db.DateTime, default= datetime.utcnow)

def __repr__(self):
    return '<Name %r>' % self.name

class userForm(FlaskForm):
    name= StringField('Name', validators=[DataRequired()])  
    email= StringField('Email', validators=[DataRequired()])
    submit= SubmitField('Enter')


@app.route('/',methods=['POST', 'GET'])
@app.route('/<id>', methods=['POST', 'GET'])
def index(id=None):
    form=userForm()
    search= request.args.get('search')

    is_update= id is not None
    user_to_edit= Users.query.get(int(id)) if is_update else None
    if form.validate_on_submit():
       
        if is_update:
            existingUser=Users.query.filter(Users.email == form.email.data, Users.id != id).first()
            if existingUser:
                flash('User Already Exist', 'warning')
            else:
                user_to_edit.name=form.name.data
                user_to_edit.email=form.email.data
                try:
                    db.session.commit()
                    flash('Edited', 'success')
                    return redirect(url_for('index'))
                except:
                     flash('Failed to edit', 'warning')
        else:
            user=Users.query.filter_by(email=form.email.data).first()
            if user is None:
                new= Users(name=form.name.data, email=form.email.data)
                db.session.add(new)
                db.session.commit()

                form.name.data=''
                form.email.data=''


    if request.method == 'GET' and is_update and user_to_edit:
        form.name.data=user_to_edit.name
        form.email.data=user_to_edit.email
    if search:
        our_users=Users.query.filter(
            or_(
                Users.name.contains(search),
                Users.email.contains(search)
            )
        ).order_by(Users.date_added).all()
    else:
     our_users=Users.query.order_by(Users.date_added).all()
    return render_template('index.html', form=form, our_users=our_users, is_update = is_update, user_id=id)


@app.route('/delete/<id>', methods=['POST'])
def delete_user(id):
    user_to_delete=Users.query.get_or_404(id)
    try:
        db.session.delete(user_to_delete)
        db.session.commit()
        return redirect(url_for('index'))
    except:
        return 'error'