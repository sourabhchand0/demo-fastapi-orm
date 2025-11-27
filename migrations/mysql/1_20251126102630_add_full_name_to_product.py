from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `products` ADD `full_name` VARCHAR(200);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE `products` DROP COLUMN `full_name`;"""


MODELS_STATE = (
    "eJztmm1v2joUx79KlFetxKqWW7Zp74DSO7YCVct2p1VVZBIDFomdOs5aNPHdZzsJcR4buK"
    "yDNe/KyTmO/fOx8z92f+rO0nuwT0bUglT/oP3UMXAg/yNhb2g6cN21VfxmYGJLPyI8POky"
    "8RgFJuPWKbA9yE0W9EyKXIYIFr6yNc0hFrS1R8TmGoU2EA+9OXI9jRHtmhLLN9mJaM8iJm"
    "8Q4dnmoT5GDz40GJlBNpcDu7vnZoQt+AQ98fNON32PEQdSAzoA2Tp/fqd7DDBfDsakEDBo"
    "GYDp9yLUXRhTBG0rwQhZwlXaDbZ0pa2P2aV0FCOYGCaxfQfHzu6SzQleeyPMhHUGMaTifd"
    "zGqC/QYd+2Q8YRzWBUsUswHCXGglPg22ICRHSGf2RUuIYmk3Pkc8d748kBzsRb3jTPzt+d"
    "v//n7fl77iJ7sra8WwXDi8ceBEoCw7G+ks8BA4GHRB5zW6OXhgzC7hzQfIaZwBROPog0zg"
    "heGc/IEAONE3hHRB3wZNgQz9hcYDw9LeH3tX3T/di+OeJexxJkDrggZ7cht448UHStVhV0"
    "rVYaHSMM2AZwiB8suSS4C2giB9j57NKhKXJWEHsStrGfFEugXfS6/UH76ujstNE8Fr3nWz"
    "xiUOV5nsnEeKesmoFxxMtlnu5CbAksu0q/VpWF28qu2/hrkk09/oQhBxas20RkOvPC0JPo"
    "j/3MPZ2PwRphexl+qUoQjvuD3u24PbgWI3E8ITYEova4J540pXWZsh69lVlLuPYIJMm6Ee"
    "2//vijJn5q30fDniRIPDaj8o2x3/i7LvoEfEYMTB4NYCkf1cgagUlMrO9aW05sMrKe2D86"
    "sbLzQuZNF4pgEYYJMBePgFpG4okiARl0crbBThh2+fkm1Kk5s6xI7D5vZj/neBUlbmRVcZ"
    "EmKeKVfeQ0nbQFYDCTvRbvXjWySAoqkghXeVVirCenYmkimg1rDBvhBceiSbtaX3gFtUn1"
    "2CrFSdh/KyhL3CBc/q6LkR0XIw8+wAyx5Qb01JDnGe7HOt4NRuXLhxEzXIrMnAKuVE0nA2"
    "stzX38iSwxNgSphtUYtXjPrL6Q1ZDXupCVj0t1cMmg14QuoxJTCZiFeEkoRDP8GS4lyz7v"
    "EsC5u1/qzHX/ABaJQW6m4HEtShLrio+PiyIYrN5u+7bbvujpeRn4/8ldxw0dLrvk0sqnV1"
    "yZ/EZVHtHNanKFe6EiD4dVUY6HLaoH/mNCGUEe1EY3g6wGrxJQRXjLgUnRbfLsmREqRR7y"
    "DN5d9APW+nvn+nvTO4BXevQ/5Y1vfF+SCNoKWJhMh8dLfXuG2Bg+FSzMVNiBMCs7eOt9Gy"
    "fO3IYRtEH723Hi3O1qNPw3co8P3Ybdq1Enoxk3r/vqki9xfULMhbHF0UM28OXE9+mf/ogo"
    "FyrKx7nyFagScyDrOrkXnlXaC8+ye2EsXzK4OoTYEOAClaLGpZBNeODvSrS1gtn1Wu2MRl"
    "eJzbDTT+92XwadHoeYWsk5GVhf6f0NNz/1ld5fOrHbX+ml7o7qi73dHSG0IReBcz17ghA+"
    "aJQcIIDY5bnjg2IGzx8B1PX9VtKsuL7/AamXW4QVKzUl5ECr/G3/S01k/wagQvfDhLS1nO"
    "WtMpj3X3yfbkfDAs0Vh6RgfcF8EHcWMllDs5HH7vcTXQkpMeryCj9dzKe+raKBTt7Vxkse"
    "M69+AUnPCPg="
)
