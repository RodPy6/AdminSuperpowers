import requests
import nikiforos_i18n
import central_intelligence_db
from exceptions import EmailFailureError, SecurityError
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from config import AUTH_APP_URL, FLASK_SECRET_KEY, SESSION_COOKIE_DOMAIN, SERVER_UPTIME_MONITOR_URL, LOCAL_UPTIME_MONITOR_URL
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


def fetch_monitored_services():

    try:
        response = requests.get(f"{SERVER_UPTIME_MONITOR_URL}/admin/fetch_monitored_services",
                                cookies=request.cookies,
                                timeout=5,
                                allow_redirects=False)
        services = response.json()
        return services

    except requests.exceptions.RequestException:
        raise APIError


def fetch_monitor_status():
    try:
        response = requests.get(f"{LOCAL_UPTIME_MONITOR_URL}/admin/fetch_monitored_services",
                                cookies=request.cookies,
                                timeout=5,
                                allow_redirects=False)
        services = response.json()
        return services

    except requests.exceptions.RequestException:
        raise APIError


@app.context_processor
def context_processor():
    theme = central_intelligence_db.fetch_theme()
    themes = central_intelligence_db.fetch_themes()

    try:
        monitor_status = fetch_monitor_status()
    except APIError:
        monitor_status = [("Failed.", "Failed.", "Failed.")]

    try:
        monitored_services = fetch_monitored_services()
    except APIError:
        monitored_services = [("Failed.", "Failed.", "Failed.")]

    try:
        user_count = fetch_user_count()
    except APIError:
        user_count = "API request for user count to auth database failed."

    github, email, content = central_intelligence_db.fetch_landing_page_info()

    return {"theme": theme,
            "themes": themes,
            "user_count": user_count,
            "github": github,
            "email": email,
            "content": content,
            "monitored_services": monitored_services,
            "monitor_status": monitor_status
            }


@app.route("/admin/monitor_service_health")
def monitor_service_health():
    return jsonify("OK"), 200


@app.route("/admin_dashboard", methods=["GET", "POST"])
def admin_dashboard():
    return render_template("admin_dashboard.html")


# LANDING PAGE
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


# USER INFO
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


# THEMES
@app.route("/fetch_themes", methods=["POST"])
def fetch_themes():
    central_intelligence_db.fetch_themes()
    return 200


@app.route("/add_theme", methods=["POST"])
def add_theme():
    theme = request.form["theme"]
    central_intelligence_db.add_theme(theme)
    return "Theme added successfully", 200


@app.route("/update_theme", methods=["POST"])
def update_theme():
    theme_name = request.form["theme_name"]
    new_name = request.form["new_theme_name"]
    central_intelligence_db.update_theme(theme_name, new_name)
    return "Theme name updated successfully", 200


@app.route("/delete_theme", methods=["POST"])
def delete_theme():
    theme_name = request.form["theme_name"]
    central_intelligence_db.delete_theme(theme_name)
    return f"Theme {theme_name} deleted successfully.", 200


@app.route("/change_theme", methods=["POST"])
def change_theme():
    theme_name = request.form["theme_name"]
    central_intelligence_db.change_active_theme(theme_name)
    return f"Theme switched to {theme_name}.", 200


# MONITORING
@app.route("/monitor/start_monitoring_this_service", methods=["POST"])
def start_monitoring_this_service():

    try:
        monitor = request.form["monitor_location"]
        if monitor == "local":
            monitor = LOCAL_UPTIME_MONITOR_URL
        elif monitor == "remote":
            monitor = SERVER_UPTIME_MONITOR_URL

        new_service_url = request.form["service_url"]
        new_service = {"start_monitoring_this_service": new_service_url}
        response = requests.post(f"{monitor}/admin/start_monitoring_this_service",
                                 json=new_service,
                                 cookies=request.cookies,
                                 timeout=5,
                                 allow_redirects=False
                                 )

        if response.status_code == 302:
            flash("Access Denied.", "warning")
            return redirect(url_for("admin_dashboard"))

        if response.status_code in [409, 500]:
            flash(response.json(), "error")
            return redirect(url_for("admin_dashboard"))

        if response.status_code != 201:
            flash(f"Failed to start monitoring service {new_service_url}.", "error")
            return redirect(url_for("admin_dashboard"))

        flash(response.json(), "success")
        return redirect(url_for("admin_dashboard"))

    except requests.exceptions.RequestException:
        flash("Could not reach the monitor.", "error")
        return redirect(url_for("admin_dashboard"))



@app.route("/monitor/stop_monitoring_this_service", methods=["DELETE"])
def stop_monitoring_this_service():

    try:
        monitor = request.form["monitor_location"]
        if monitor == "local":
            monitor = LOCAL_UPTIME_MONITOR_URL
        elif monitor == "remote":
            monitor = SERVER_UPTIME_MONITOR_URL

        service_url = request.form["service_url"]
        service = {"stop_monitoring_this_service": service_url}
        response = requests.delete(f"{monitor}/admin/stop_monitoring_this_service",
                                 json=service,
                                 cookies=request.cookies,
                                 timeout=5,
                                 allow_redirects=False
                                 )

        if response.status_code == 302:
            flash("Access Denied.", "warning")
            return redirect(url_for("admin_dashboard"))

        if response.status_code ==  500:
            flash(response.json(), "error")
            return redirect(url_for("admin_dashboard"))

        if response.status_code != 200:
            flash(f"Failed to stop monitoring service {service_url}.", "error")
            return redirect(url_for("admin_dashboard"))

        flash(response.json(), "success")
        return redirect(url_for("admin_dashboard"))

    except requests.exceptions.RequestException:
        flash("Could not reach the monitor.", "error")
        return redirect(url_for("admin_dashboard"))


@app.route("/monitor/pause_service_monitoring", methods=["PUT"])
def pause_service_monitoring():

    try:
        monitor = request.form["monitor_location"]
        if monitor == "local":
            monitor = LOCAL_UPTIME_MONITOR_URL
        elif monitor == "remote":
            monitor = SERVER_UPTIME_MONITOR_URL

        service_url = request.form["service_url"]
        service = {"pause_service_monitoring": service_url}
        response = requests.put(f"{monitor}/admin/pause_service_monitoring",
                                json=service,
                                cookies=request.cookies,
                                timeout=5,
                                allow_redirects=False)
        if response.status_code == 302:
            flash("Access Denied.", "warning")
            return redirect(url_for("admin_dashboard"))

        if response.status_code == 500:
            flash(response.json(), "error")
            return redirect(url_for("admin_dashboard"))

        if response.status_code != 200:
            flash(f"Failed to pause monitoring for service {service_url}.", "error")
            return redirect(url_for("admin_dashboard"))

        flash(f"Service {service_url} paused.", f"success")
        return redirect(url_for("admin_dashboard"))

    except requests.exceptions.RequestException:
        flash("Could not reach the monitor.", "error")
        return redirect(url_for("admin_dashboard"))


@app.route("/monitor/unpause_service_monitoring", methods=["PUT"])
def unpause_service_monitoring():

    try:
        monitor = request.form["monitor_location"]
        if monitor == "local":
            monitor = LOCAL_UPTIME_MONITOR_URL
        elif monitor == "remote":
            monitor = SERVER_UPTIME_MONITOR_URL


        service_url = request.form["service_url"]
        service = {"unpause_service_monitoring": service_url}
        response = requests.put(f"{monitor}/admin/unpause_service_monitoring",
                                json=service,
                                cookies=request.cookies,
                                timeout=5,
                                allow_redirects=False)
        if response.status_code == 302:
            flash("Access Denied.", "warning")
            return redirect(url_for("admin_dashboard"))

        if response.status_code == 500:
            flash(response.json(), "error")
            return redirect(url_for("admin_dashboard"))

        if response.status_code != 200:
            flash(f"Failed to unpause monitoring for service {service_url}.", "error")
            return redirect(url_for("admin_dashboard"))

        flash(f"Service {service_url} unpaused.", f"success")
        return redirect(url_for("admin_dashboard"))

    except requests.exceptions.RequestException:
        flash("Could not reach the monitor.", "error")
        return redirect(url_for("admin_dashboard"))




if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=False)
