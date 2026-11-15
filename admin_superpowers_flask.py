import requests
import nikiforos_i18n
import central_intelligence_db
from config import AUTH_APP_URL, FLASK_SECRET_KEY, SESSION_COOKIE_DOMAIN
from exceptions import EmailFailureError, SecurityError
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from exceptions import DatabaseError, SecurityError, InputError, OopsMyFaultError, NotFound, APIError, NotAuthorizedUserError, NonExistentUserError

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY
app.config["SESSION_COOKIE_DOMAIN"] = SESSION_COOKIE_DOMAIN
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

nikiforos_i18n.init_app(app)

PUBLIC_ENDPOINTS = {"monitor_service_health", "static"}


@app.errorhandler(SecurityError)
def security_error(e):
    app.logger.error(e)
    flash("Κάτι πήγε στραβά🥸", "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(DatabaseError)
def database_error(e):
    app.logger.error(e)
    flash("Κάτι πήγε στραβά🥸", "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(InputError)
def input_error(e):
    flash(str(e), "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(NotFound)
def not_found(e):
    flash(str(e), "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(EmailFailureError)
def email_failure_error(e):
    app.logger.error(e)
    flash(str(e), "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(NonExistentUserError)
def nonexistent_user_error(e):
    session.clear()
    flash("This account no longer exists.", "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(NotAuthorizedUserError)
def not_authorized_user_error(e):
    flash("Not authorized for this action.", "error")
    return redirect(f"{AUTH_APP_URL}/auth")


@app.errorhandler(APIError)
def api_error(e):
    flash(str(e), "error")
    return redirect(url_for("admin_dashboard"))


@app.before_request
def protect_routes():
    if request.endpoint in PUBLIC_ENDPOINTS:
        return

    if request.endpoint is None or not session.get("user_id"):
        return redirect(f"{AUTH_APP_URL}/auth")

    status = ask_auth_if_is_admin()
    if status == 404:
        raise NonExistentUserError
    if status != 200:
        raise NotAuthorizedUserError


def ask_auth_if_is_admin():
    try:
        response = requests.get(
            f"{AUTH_APP_URL}/api/admin/check_if_is_admin",
                cookies=request.cookies,
                timeout=5,
                allow_redirects=False
                )
        return response.status_code

    except requests.exceptions.RequestException as e:
        return 500


@app.context_processor
def context_processor():
    theme = central_intelligence_db.fetch_theme()
    return {"theme": theme}


@app.route("/admin/monitor_service_health")
def monitor_service_health():
    return jsonify("OK"), 200


@app.route("/admin_dashboard", methods=["GET", "POST"])
def admin_dashboard():
    return render_template("admin_dashboard.html")


@app.route("/update_landing_page_github", methods=["PUT"])
def update_landing_page_github():
    data = request.form

    central_intelligence_db.update_github(data["github"])
    return "Github updated successfully", 200


@app.route("/update_landing_page_email", methods=["PUT"])
def update_landing_page_email():

    data = request.form

    central_intelligence_db.update_email(data["developer_email"])
    return "Email updated successfully", 200


@app.route("/update_landing_page_content", methods=["PUT"])
def update_landing_page_content():

    data = request.form

    central_intelligence_db.update_content(data["developer_info"])
    return "Content updated successfully", 200


@app.route("/erase_landing_page_github", methods=["PUT"])
def erase_landing_page_github():

    central_intelligence_db.erase_github()
    return "Github erased successfully", 200


@app.route("/erase_landing_page_email", methods=["PUT"])
def erase_landing_page_email():

    central_intelligence_db.erase_email()
    return "Email erased successfully", 200


@app.route("/erase_landing_page_content", methods=["PUT"])
def erase_landing_page_content():

    central_intelligence_db.erase_content()
    return "Content erased successfully", 200


@app.route("/fetch_user_count", methods=["GET"])
def fetch_user_count():
    try:
        data = requests.get(f"{AUTH_APP_URL}/api/admin/return_user_count",
                            cookies=request.cookies,
                            timeout=5,
                            allow_redirects=False)
        data = data.json()
        session["registered_user_count"] = data
        return redirect(url_for("admin_dashboard"))
    except Exception as e:
        raise APIError("Failed to fetch registered user count.") from e


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=False)
