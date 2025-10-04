from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, DateTimeField, SubmitField
from wtforms.validators import DataRequired, Optional, Length, NumberRange
from models import Product, Location
from datetime import datetime

class ProductForm(FlaskForm):
    product_id = StringField('Product ID', validators=[DataRequired(), Length(max=64)])
    name = StringField('Product Name', validators=[DataRequired(), Length(max=200)])
    submit = SubmitField('Save')

class LocationForm(FlaskForm):
    location_id = StringField('Location ID', validators=[DataRequired(), Length(max=64)])
    name = StringField('Location Name', validators=[DataRequired(), Length(max=200)])
    submit = SubmitField('Save')

class MovementForm(FlaskForm):
    movement_id = StringField('Movement ID', validators=[DataRequired(), Length(max=64)])
    timestamp = DateTimeField('Timestamp (YYYY-mm-dd HH:MM)', format='%Y-%m-%d %H:%M', validators=[Optional()])
    from_location = SelectField('From Location (leave blank for incoming)', choices=[], validators=[Optional()])
    to_location = SelectField('To Location (leave blank for outgoing)', choices=[], validators=[Optional()])
    product_id = SelectField('Product', choices=[], validators=[DataRequired()])
    qty = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Save')

    def populate_choices(self):
        # called from views to fill choices dynamically
        prods = Product.query.all()
        locs = Location.query.all()
        self.product_id.choices = [(p.product_id, f"{p.product_id} — {p.name}") for p in prods]
        # Add an empty choice for None
        loc_choices = [('', '--- None ---')] + [(l.location_id, f"{l.location_id} — {l.name}") for l in locs]
        self.from_location.choices = loc_choices
        self.to_location.choices = loc_choices
