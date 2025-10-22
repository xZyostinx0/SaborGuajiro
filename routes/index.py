from flask import render_template, Blueprint, current_app, request, redirect, url_for, flash 

index_bp = Blueprint("index", __name__)

@index_bp.route("/")
def index():
    return render_template("index/index.html")