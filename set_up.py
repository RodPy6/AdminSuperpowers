import config
from central_intelligence_db import get_central_data_base


def create_tables():
    with get_central_data_base() as cursor:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS landing_page(

        github                      VARCHAR(255) DEFAULT 'GITHUB',
        email                       VARCHAR(50) DEFAULT 'EMAIL',
        content                     VARCHAR(5000) DEFAULT 'CONTENT'
        )
        """)

        cursor.execute("""
        SELECT
            COUNT(*)
        FROM
            landing_page
        """)
        if not cursor.fetchone()[0]:
            cursor.execute("""
            INSERT INTO
                landing_page
                    (github, email, content)
            VALUES
                (%s, %s, %s)
            """, (config.GITHUB, config.NIKIFOROS_EMAIL, config.DEFAULT_LANDING_PAGE_CONTENT))

        # cursor.execute("""
        # CREATE TABLE IF NOT EXISTS app_categories(
        #
        # id                          INT PRIMARY KEY AUTO_INCREMENT,
        # name                        VARCHAR(50),
        # is_active                   BOOLEAN NOT NULL DEFAULT FALSE
        # )
        # """)
        #
        # cursor.execute("""
        # CREATE TABLE IF NOT EXISTS apps(
        #
        # id                          INT PRIMARY KEY AUTO_INCREMENT,
        # name                        VARCHAR(50) NOT NULL,
        # app_category_id             INT NOT NULL DEFAULT 0,
        # is_active                   BOOLEAN NOT NULL DEFAULT FALSE,
        #
        # FOREIGN KEY (app_category_id) REFERENCES app_categories(id)
        # )
        # """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS themes(

        id                          INT PRIMARY KEY AUTO_INCREMENT,
        theme                       VARCHAR(50) NOT NULL UNIQUE,
        is_active                   BOOLEAN DEFAULT FALSE NOT NULL
        )
        """)

        # cursor.execute("""
        # CREATE TABLE IF NOT EXISTS clearance(
        # app_category                VARCHAR(50),
        # level_needed                INT NOT NULL,
        #
        # FOREIGN KEY (app_category) REFERENCES apps(category)
        # )
        # """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS downloadable_applications(
        
        id                          INTEGER PRIMARY KEY AUTO_INCREMENT,
        name                        VARCHAR(50) NOT NULL,
        extension                   VARCHAR(20) NOT NULL,
        minimum_clearance           INTEGER NOT NULL DEFAULT 3,
        os                          VARCHAR(20)  NOT NULL,
        description                 VARCHAR(500) NOT NULL DEFAULT '',
        is_active                   BOOLEAN NOT NULL DEFAULT TRUE
        )
        """)
        return True


if __name__ == "__main__":
    create_tables()
