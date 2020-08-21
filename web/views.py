import logging

from flask import Flask, request
from flask import redirect
from flask import render_template
from flask import url_for

import time
from greengrass.shadow.bottle_shadow import BottleShadow

app = Flask(__name__, template_folder='templates')
logger = logging.getLogger()


shadow = BottleShadow()


@app.route('/')
def index():
    water_in_the_bottle = shadow.get_weight()
    water_type_in_the_bottle = shadow.get_water_type_in_the_bottle()
    schedules = shadow.get_schedules()
    app.logger.info("The reminder schedule is {}".format(schedules))
    return render_template("index.html",
                           water_in_the_bottle=water_in_the_bottle,
                           water_type_in_the_bottle=water_type_in_the_bottle,
                           schedules=schedules)


def valid_schedule(t, quantity):
    app.logger.info("Checking schedule format {} {}".format(t, quantity))
    try:
        time.strptime(t, "%H:%M")
        int(quantity)


        return True
    except ValueError:
        app.logger.info("Failed")
        return False


@app.route('/api/schedules/update', methods=['POST'])
def schedule_update():
    time_ = request.form['time']
    quantity = request.form['quantity']
    app.logger.info("schedule update {} : {}, {}:{}".format(time_,type(time_),  quantity, type(quantity)))
    if valid_schedule(time_, quantity):
        shadow.add_schedule(time_, quantity)
        return redirect(url_for("index"))
    else:
        error = "Invalid schedule format"
        return render_template("index.html", error=error)


@app.route('/api/schedules/destroy', methods=["POST"])
def schedule_destroy():
    time_ = request.form['time']
    quantity = request.form['quantity']
    app.logger.info("schedule destroy {} : {}, {}:{}".format(time_,type(time_),  quantity, type(quantity)))
    if valid_schedule(time_, quantity):
        shadow.remove_schedule(time_)
        return redirect(url_for("index"))
    else:
        error = "Invalid schedule format"
        return render_template("index.html", error=error)
