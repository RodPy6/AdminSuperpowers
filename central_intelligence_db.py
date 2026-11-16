import config
import mysql.connector as mysql
from contextlib import contextmanager
from exceptions import DatabaseError, OopsMyFaultError, InputError


@contextmanager
def get_central_data_base():
    connection = mysql.connect(host=config.CENTRAL_DB_HOST,
                               user=config.CENTRAL_DB_USER,
                               password=config.CENTRAL_DB_PASSWORD,
                               database=config.CENTRAL_DB_NAME)

    cursor = connection.cursor()

    try:
        yield cursor
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def update_github(github: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                landing_page
            SET
                github = %s           
            """, (github, ))
            return True

    except Exception:
        raise DatabaseError("Update github failed.")


def update_email(email: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                landing_page
            SET
                email = %s           
            """, (email, ))
            return True

    except Exception:
        raise DatabaseError("Update email failed.")


def update_content(content: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                landing_page
            SET
                content = %s           
            """, (content, ))
            return True

    except Exception:
        raise DatabaseError("Update content failed.")


def erase_github():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                landing_page
            SET
                github = NULL           
            """)
            return True

    except Exception:
        raise DatabaseError("Github deletion failed.")


def erase_email():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                landing_page
            SET
                email = NULL           
            """)
            return True

    except Exception:
        raise DatabaseError("Email deletion failed.")


def erase_content():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                landing_page
            SET
                content = NULL           
            """)
            return True

    except Exception:
        raise DatabaseError("Content deletion failed.")


def fetch_landing_page_info():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            SELECT
                *
            FROM
                landing_page            
            """)
            result = cursor.fetchone()
            if not result:
                raise Exception
            return result

    except Exception:
        return config.GITHUB, config.NIKIFOROS_EMAIL, config.DEFAULT_LANDING_PAGE_CONTENT


def add_theme(theme: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            INSERT INTO
                themes
                    (theme)
            VALUES
                (%s)
            """, (theme, ))
            return True

    except mysql.IntegrityError as e:
        if e.errno == 1062:
            raise InputError(f"Theme {theme} already exists. Themes must be unique.")
        raise DatabaseError("Theme addition failed.")
    except Exception:
        raise DatabaseError("Theme addition failed.")


def update_theme(theme_name: str, new_theme_name: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                themes
            SET
                theme = %s
            WHERE
                theme = %s
            """, (new_theme_name, theme_name))
            return True

    except mysql.IntegrityError as e:
        if e.errno == 1062:
            raise InputError(f"Theme {new_theme_name} already exists.")
        raise DatabaseError("Theme update failed.")
    except Exception:
        raise DatabaseError("Theme update failed.")


def delete_theme(theme_name: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            DELETE
            FROM
                themes
            WHERE
                theme = %s
            """, (theme_name, ))
            if cursor.rowcount == 0:
                raise OopsMyFaultError(f"Theme {theme_name} does not exist.")
            return True

    except Exception:
        raise DatabaseError("Theme deletion failed.")


def fetch_themes():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            SELECT
                theme, is_active
            FROM
                themes
            """)
            return cursor.fetchall()

    except Exception:
        return [("default", True)]


def change_active_theme(theme_name: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                themes
            SET
                is_active = FALSE
            WHERE
                is_active = TRUE
            """)

            cursor.execute("""
            UPDATE
                themes
            SET
                is_active = TRUE
            WHERE
                theme = %s
            """, (theme_name, ))
            if cursor.rowcount == 0:
                raise OopsMyFaultError(f"Theme {theme_name} does not exist.")
            return True

    except OopsMyFaultError:
        raise
    except Exception:
        raise DatabaseError("Theme change failed.")


def fetch_theme():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            SELECT
                theme
            FROM
                themes
            WHERE
                is_active = TRUE
            """)
            result = cursor.fetchone()
            if result is None:
                return "default"
            return result[0]

    except Exception:
        return "default"
