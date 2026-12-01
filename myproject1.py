#AI Usage: I used Claude to help review my code for unnecessary parts and for suggesting small fixes. I decided which changes to keep and I tested everything myself to make sure it worked.

import os
import shutil
import sqlite3
from flask import Flask, request, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path

app = Flask(__name__)


if os.environ.get('GAE_ENV', '').startswith('standard'):
    path_to_file = Path('/tmp/app.db')
    if not path_to_file.exists():
        shutil.copy2(Path(__file__).parent / 'app.db', path_to_file)
else:
    path_to_file = Path(__file__).parent / 'app.db'



app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{path_to_file}"
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "isolation_level": "SERIALIZABLE"
}
sqlalchemy = SQLAlchemy(app)

class Cars(sqlalchemy.Model):
    __tablename__ = 'Cars'
    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)
    make = sqlalchemy.Column(sqlalchemy.String)
    model = sqlalchemy.Column(sqlalchemy.String)
    year = sqlalchemy.Column(sqlalchemy.Integer)
    matching_records = sqlalchemy.relationship('Services_performed', backref='car')


class Services(sqlalchemy.Model):
    __tablename__ = 'Services'
    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)
    name = sqlalchemy.Column(sqlalchemy.String)
    matching_records = sqlalchemy.relationship('Services_performed', backref='service')


class Shops(sqlalchemy.Model):
    __tablename__ = 'Shops'
    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)
    name = sqlalchemy.Column(sqlalchemy.String)
    city = sqlalchemy.Column(sqlalchemy.String)
    state = sqlalchemy.Column(sqlalchemy.String)
    matching_records = sqlalchemy.relationship('Services_performed', backref='shop')

class Services_performed(sqlalchemy.Model):
    __tablename__ = 'Services_performed'
    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)
    date_performed = sqlalchemy.Column(sqlalchemy.String)
    mileage = sqlalchemy.Column(sqlalchemy.Integer, index=True)
    price = sqlalchemy.Column(sqlalchemy.Float, index=True)

    car_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('Cars.id'), index=True)
    service_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('Services.id'), index=True)
    shop_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('Shops.id'), index=True)


@app.route('/insert_data', methods=['POST'])
def add_data():
    try:
        date_performed = request.form['date_performed']
        mileage = int(request.form['mileage'])
        price = float(request.form['price'])
        car_id = int(request.form['car_id'])
        service_id = int(request.form['service_id'])
        shop_id = int(request.form['shop_id'])

        sqlalchemy.session.add(Services_performed(date_performed=date_performed, mileage=mileage, price=price, car_id=car_id, service_id=service_id, shop_id=shop_id))
        sqlalchemy.session.commit()
    except Exception as e:
        sqlalchemy.session.rollback()
        raise e
    return redirect(url_for('view_report'))

@app.route('/update_data/<int:id>', methods=['POST'])
def update_data(id):
    try:
        record = Services_performed.query.get(id)
        record.mileage = int(request.form['mileage'])
        record.price = float(request.form['price'])

        sqlalchemy.session.commit()
    except Exception as e:
        sqlalchemy.session.rollback()
        raise e
    return redirect(url_for('view_report'))


@app.route('/delete_data/<int:id>', methods=['POST'])
def delete_data(id):
    try:
        record = Services_performed.query.get(id)
        sqlalchemy.session.delete(record)
        sqlalchemy.session.commit()
    except Exception as e:
        sqlalchemy.session.rollback()
        raise e
    return redirect(url_for('view_report'))

@app.route('/')
@app.route('/view_report', methods=['GET'])
def view_report():
    entire_list_cars = Cars.query.all()
    every_service = Services.query.all()
    every_shop = Shops.query.all()

    min_mileage_possible = request.args.get('min_mileage', 0, type=int)
    max_mileage_possible = request.args.get('max_mileage', 999999, type=int)
    min_price_possible = request.args.get('min_price', 0, type=float)
    max_price_possible = request.args.get('max_price', 10000000, type=float)

    list_off_records_after_filter = Services_performed.query.filter(
        Services_performed.mileage >= min_mileage_possible,
        Services_performed.mileage <= max_mileage_possible,
        Services_performed.price >= min_price_possible,
        Services_performed.price <= max_price_possible
    ).all()

    total_cost = 0.0
    average_cost = 0.0
    total_records = len(list_off_records_after_filter)

    if total_records > 0:
        for each_record in list_off_records_after_filter:
            total_cost = total_cost + each_record.price

        average_cost = round(total_cost / total_records, 2)

    return render_template('final_report.html', records=list_off_records_after_filter, cars=entire_list_cars, services=every_service, shops=every_shop, total_records=total_records, average_cost=average_cost)


if __name__ == '__main__':
    app.run(port=8080)
