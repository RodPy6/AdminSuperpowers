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


@contextmanager
def get_auth_data_base():
    connection = mysql.connect(
        host=config.AUTH_DB_HOST,
        user=config.AUTH_DB_USER,
        password=config.AUTH_DB_PASSWORD,
        database=config.AUTH_DB_NAME
    )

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


def create_tables():
    with get_central_data_base() as cursor:

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS landing_page(
        
        github                      VARCHAR(255) DEFAULT %s,
        email                       VARCHAR(50) DEFAULT %s,
        content                     VARCHAR(5000) DEFAULT 'Hello friend!👋🏻'
        )
        """, (config.NIKIFOROS_EMAIL, config.GITHUB))

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS app_categories(

        id                          INT PRIMARY KEY AUTO_INCREMENT,
        name                        VARCHAR(50),
        is_active                   BOOLEAN NOT NULL DEFAULT FALSE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS apps(

        id                          INT PRIMARY KEY AUTO_INCREMENT,
        name                        VARCHAR(50) NOT NULL,
        app_category_id             INT NOT NULL DEFAULT 0,
        is_active                   BOOLEAN NOT NULL DEFAULT FALSE,
        
        FOREIGN KEY (app_category_id) REFERENCES app_categories(id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS themes(
        
        id                          INT PRIMARY KEY AUTO_INCREMENT,
        theme                       VARCHAR(50) NOT NULL,
        is_active                   BOOLEAN DEFAULT FALSE NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS templates(
        id                          INT PRIMARY KEY AUTO_INCREMENT,
        name                        VARCHAR(100) UNIQUE NOT NULL,
        app_id                      INT NOT NULL,
        theme_id                    INT NOT NULL,
        
        FOREIGN KEY (theme_id) REFERENCES themes(id) ON DELETE CASCADE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS clearance(
        app_category                VARCHAR(50),
        level_needed                INT NOT NULL,
        
        FOREIGN KEY (app_category) REFERENCES apps(category)
        )
        """)


def update_git_hub(github: str):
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


def erase_git_hub():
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
            return cursor.fetchall()

    except Exception:
        raise DatabaseError("Landing page info fetch failed.")


def fetch_registered_users():
    try:
        with get_auth_data_base() as cursor:
            cursor.execute("""
            SELECT
                COUNT(*) AS registered_users
            FROM
                users
            """)
            return cursor.fetchone()[0]

    except Exception:
        raise DatabaseError("Fetching registered users failed.")


def update_invitation_code(new_code: str):
    try:
        with get_auth_data_base() as cursor:
            cursor.execute("""
            UPDATE
                invitation
            SET
                code = %s
            """, (new_code, ))
            if cursor.rowcount == 0:
                raise InputError("The invitation code is identical.")
            return True

    except InputError:
        raise
    except Exception:
        raise DatabaseError("Invitation code update failed.")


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


def update_theme(theme_id: int, new_theme_name: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                themes
            SET
                theme = %s
            WHERE
                id = %s
            """, (new_theme_name, theme_id))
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
                *
            FROM
                themes
            """)
            return cursor.fetchall()

    except Exception:
        raise DatabaseError("Themes fetch failed.")


def change_active_theme(theme_id: int):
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
                id = %s
            """, (theme_id, ))
            if cursor.rowcount == 0:
                raise OopsMyFaultError(f"Theme {theme_id} does not exist.")
            return True

    except OopsMyFaultError:
        raise
    except Exception:
        raise DatabaseError("Theme change failed.")


def fetch_active_theme():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            SELECT
                id
            FROM
                themes
            WHERE
                is_active = TRUE
            """)
            result = cursor.fetchone()
            if result is None:
                raise OopsMyFaultError("No active theme found. Themes have not been added")
            return result[0]

    except OopsMyFaultError:
        raise
    except Exception:
        raise DatabaseError("Fetching theme failed.")


def add_template(template_name: str, app_id: str, theme_id: int):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            INSERT INTO
                templates
                    (name, app_id, theme_id)
            VALUES
                (%s, %s, %s)
            """, (template_name, app_id, theme_id))
            return True

    except mysql.IntegrityError as e:
        if e.errno == 1062:
            raise InputError(f"Template {template_name} already exists. Templates must be unique.")
        raise DatabaseError("Template addition failed.")
    except Exception:
        raise DatabaseError("Template addition failed.")


def update_template(theme_id: int, new_theme_name: str):
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            UPDATE
                themes
            SET
                theme = %s
            WHERE
                id = %s
            """, (new_theme_name, theme_id))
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

    except OopsMyFaultError:
        raise
    except Exception:
        raise DatabaseError("Theme deletion failed.")


def fetch_themes():
    try:
        with get_central_data_base() as cursor:
            cursor.execute("""
            SELECT
                *
            FROM
                themes
            """)
            return cursor.fetchall()

    except Exception:
        raise DatabaseError("Themes fetch failed.")


        # cursor.execute("""
        # CREATE TABLE IF NOT EXISTS themes(
        #
        # id                          INT PRIMARY KEY AUTO_INCREMENT,
        # theme                       VARCHAR(50) NOT NULL,
        # is active                   BOOLEAN UNIQUE DEFAULT FALSE NOT NULL
        # )
        # """)
        #
        # cursor.execute("""
        # CREATE TABLE IF NOT EXISTS templates(
        # id                          INT PRIMARY KEY AUTO_INCREMENT,
        # app_id
        # theme_id                    INT NOT NULL,
        # name                        VARCHAR(100) NOT NULL,
        #
        # FOREIGN KEY (theme_id) REFERENCES themes(id)
        # )
        # """)
