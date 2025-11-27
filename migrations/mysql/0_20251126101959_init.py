from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS `orders` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `customer_name` VARCHAR(200) NOT NULL,
    `customer_email` VARCHAR(255) NOT NULL,
    `total_amount` DECIMAL(10,2) NOT NULL,
    `status` VARCHAR(50) NOT NULL  DEFAULT 'pending',
    `created_at` DATETIME(6) NOT NULL  DEFAULT CURRENT_TIMESTAMP(6),
    `updated_at` DATETIME(6) NOT NULL  DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    KEY `idx_orders_custome_701fbb` (`customer_email`),
    KEY `idx_orders_status_c63842` (`status`, `created_at`)
) CHARACTER SET utf8mb4 COMMENT='Order model with relationships to Product.';
CREATE TABLE IF NOT EXISTS `products` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(200) NOT NULL,
    `description` LONGTEXT,
    `price` DECIMAL(10,2) NOT NULL,
    `stock_quantity` INT NOT NULL  DEFAULT 0,
    `category` VARCHAR(100),
    `is_active` BOOL NOT NULL  DEFAULT 1,
    `created_at` DATETIME(6) NOT NULL  DEFAULT CURRENT_TIMESTAMP(6),
    `updated_at` DATETIME(6) NOT NULL  DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    KEY `idx_products_name_625ba0` (`name`),
    KEY `idx_products_categor_7be8b8` (`category`, `is_active`)
) CHARACTER SET utf8mb4 COMMENT='Product model with Tortoise ORM.';
CREATE TABLE IF NOT EXISTS `order_items` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `quantity` INT NOT NULL,
    `unit_price` DECIMAL(10,2) NOT NULL,
    `subtotal` DECIMAL(10,2) NOT NULL,
    `order_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    CONSTRAINT `fk_order_it_orders_b892ad0e` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_order_it_products_aebdc7ef` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE,
    KEY `idx_order_items_order_i_3cb419` (`order_id`),
    KEY `idx_order_items_product_a2ee0f` (`product_id`)
) CHARACTER SET utf8mb4 COMMENT='OrderItem model linking Orders to Products.';
CREATE TABLE IF NOT EXISTS `aerich` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `version` VARCHAR(255) NOT NULL,
    `app` VARCHAR(100) NOT NULL,
    `content` JSON NOT NULL
) CHARACTER SET utf8mb4;"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztml9z2jgQwL+Kx0/JDJdJuNB27g0IuXINOJO4d51mMh5hK6DBlhxZbsJ0+O6VZBvL/4"
    "jhaAqN3/BqV9b+tJJ2Lb7r3iJ4dE8M6kCq/6V91zHwIP+Rkbc0Hfj+SiqeGZi4Uo8IjUCq"
    "TAJGgc249AG4AeQiBwY2RT5DBAtd2ZvmEQe62hNiM41CF4jGYIb8QGNEu6bECW12IvpziM"
    "07RHi6uWmI0WMILUamkM2kY3f3XIywA59hIB7vdDsMGPEgtaAHkKvz9js9YICF0hmbQsCg"
    "YwGm3wtTf249IOg6GUbIEapSbrGFL2VDzC6lovBgYtnEDT2cKvsLNiN4pY0wE9IpxJCK93"
    "EZo6FAh0PXjRknNCOvUpXIHcXGgQ8gdMUECOsC/0SocI1FNufI546PJpAOTsVb/mifnb8/"
    "//Dnu/MPXEWOZCV5v4zcS32PDCWBsakvZTtgINKQyFNuK/RSUEDYnwFazrBgmMPJncjjTO"
    "Ct45kIUqBpAO+IqAeeLRfiKZsJjKena/j9273pf+zeHHGtYwmyBFwUs9uQW1keKLpOpw66"
    "TiePjhEGXAt4JIyWXBbcBbSRB9xydnnTHDknsj2J+9hPimugXQz6w1H36ujstNU+FqPnWz"
    "xiUOV5XojEdKesG4GpxetFnu5D7Agsuwq/Tp2F2ymu2/Q0KYYeb2HIgxXrNmOZj7zY9CT5"
    "sZ+xp3MfHAO7i/ikWoPQHI4Gt2Z3dC088QKRbAhEXXMgWtpSushJj97JqCU894hSklUn2n"
    "9D86MmHrWvxnggCZKATal8Y6pnftXFmEDIiIXJkwUc5VBNpAmYzMSGvrPlxGYtm4n9pRMr"
    "By/SvIe5krAIwQTY8ydAHSvToqSADHol22AvNrv8dBPnqSWzrKTYQ97Nfs7xMgncRKriIm"
    "1SxavY5LW9vARgMJWjFu9etopIKiqSBNf6qsRaTU7N0kR0G9cYLsJzjkWTcrW+CCpqk/q2"
    "dYqTePxOVJb4kbl8boqRHRcjjyHADLHFBvRUk5cZ7sc63g1G5eTDiFk+RXZJAbc2m84aNr"
    "k01wknssTYEKRq1mDU0j2z/kJWTd7qQlYOl/rgskZvCV0hS8wFYBHiJaEQTfEnuJAsh3xI"
    "AJfufrlvrvsHsCoZ5GIKnlZJSWZdcf94UgSj1dvv3va7FwO9LAL/P7nrtKPDZZddWuX0qi"
    "uTn5iVJ3SLObnCvTIjj92qmY7HPaof/E1CGUEB1IybUTEHr2NQJ/GWjsmk2+bRMyVUJnko"
    "sPhw0TfY5N87z783vQN4o5/+1bcXaJnwuSLQcmZbQYsDaj9SQ3Pwxcx8Qxon0EbdL8eZ70"
    "hXxvjvRD39iDTuXxm9Qg60eR3TlDCZ6wBiz60tSumi4eslk6e/elNULgiUw6b2lZ5icyDr"
    "OrsXntXaC8+Ke2F6HBdw9QhxIcAVp65ql0M24YY/K9BWJ/Ku12rPMK4ym2FvmN/tPo96Aw"
    "4xt5JLIrC5ovodbjKaK6rfdGK3v6LK3YU0F1W7K4m7kCeBM71YEccNrTUFMUhVXiqHqxm8"
    "XNI29epWqVl1vfoN0qC0CKvO1BSTA61at/3XlYj+DUDF6ocJaet0lvfKYNm/0v65NcYVOV"
    "dqkoP1GXMn7hxks5bmooDd7ye6NaSE1+sr/HwxnztbRQe9sk/1r/nZdPkDdsmmPA=="
)
