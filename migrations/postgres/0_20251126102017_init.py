from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "users" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(100) NOT NULL,
    "email" VARCHAR(255) NOT NULL UNIQUE,
    "age" INT,
    "is_active" BOOL NOT NULL  DEFAULT True,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS "idx_users_email_133a6f" ON "users" ("email");
CREATE INDEX IF NOT EXISTS "idx_users_is_acti_fe165a" ON "users" ("is_active", "created_at");
COMMENT ON TABLE "users" IS 'User model with Tortoise ORM.';"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztlltv2jAUx79KlKcibahl9KK9QctUpAETSzepqIpMbIKFY6eJM4oqvvvOcRJy4bKuot"
    "se9pT47/9xzvn5lmc7VLH2IxY372IW2R+tZ1uSgMFLreedZZMwLOsoaTIVxpyAxyhkGuuI"
    "eBrEGRExA4my2It4qLmSaMXhrEBRJqwl13PLUZFWPGbWaDxo4hBUeTAGl/6L3Inkjwlztf"
    "KZnpsSJg8gc0nZEyQJzYnNAsKFDfLE5rEL2fEfDGO9iBHNqEu0/YBB4cKdcSZohQOnaDW6"
    "q1eh0fpSfzJGTHfqekokgSzM4UrPldy4udSo+kyyCL8Hmo4SRCMTITKEOa20nsKSFlKKoW"
    "xGEoGAMXqLby6WIGaSpyTODWQTmwJ9/Mr71ln7sn314aJ9BRaTyUa5XKflFbWngYbA0LHX"
    "pp9okjoM7IKbeW6Ru56TaDe63F+DBynX4eWoDtHLhQJfsRyPxC8gT65g0tdzaJ6dnh6g9a"
    "0zvr7tjE/A1TDYCkzp2vwNTpuA44B682VWwdQ6P38BJnDVMRF/x2Lauw0z96/34Q5CWf1/"
    "ciUdZSeWTqzyGVcl1lVKMCL3HF7luBq7KQS+1T7crLhX0TuApjsafcakgzh+FEboO9hWcE"
    "Ol99bwbtDtwb5soAwmrtlupqWrYgvqDfRoHrDdVKuRNaw0C23mL//oWQc10JEUq2y2DjB3"
    "+oPeV6cz+FIBf9NxetjTMuqqpp5cNKrTshnE+t53bi1sWvejYc8QzP8/yj7n3sacSKKVK9"
    "XSJbR0lOVqDqYysUlIXzmx1cj/E/tXJ9Ykj/9ws0XpbwSFKfEWSxJRd6tHtdQ+73ZX0Arq"
    "CpFwz9CM7Xr9E/1Vna0="
)
