from faker import Faker


class Fake:
    """
    Класс для генерации случайных тестовых данных с использованием библиотеки Faker.
    """

    def __init__(self, faker: Faker):
        """
        :param faker: Экземпляр класса Faker, который будет использоваться для генерации данных.
        """
        self.faker = faker

    def text(self) -> str:
        """
        Генерирует случайный текст.

        :return: Случайный текст.
        """
        return self.faker.text()

    def uuid4(self) -> str:
        """
        Генерирует случайный UUID4.

        :return: Случайный UUID4.
        """
        return self.faker.uuid4()



    def email(self, domain:str| None = None) -> str:
        """
         :param domain: Домен электронной почты (например, "example.com").
        Если не указан, будет использован случайный домен.
        :return: Случайный email.
        """
        return self.faker.email(domain=domain)


    def email_length(self, length: int, domain: str = "example.com") -> str:
        """Генерирует email заданной длины."""
        if length < 5:
            raise ValueError('Минимальная длина email — 5 символов')

        if length <= 6:
            local_part = self.faker.lexify(text='?')
            domain = self.faker.lexify(text='?')
            tld = self.faker.lexify(text='?' * (length - 4))

            return f'{local_part}@{domain}.{tld}'

        local_part = self.faker.lexify(text='?' * 10)
        remaining_length = length - len(local_part) - len('@') - len('.com')

        labels = []
        while remaining_length > 0:
            label_length = min(60, remaining_length)
            labels.append('a' * label_length)
            remaining_length -= label_length + 1

        return f'{local_part}@{".".join(labels)}.com'



    def sentence(self) -> str:
        """
        Генерирует случайное предложение.

        :return: Случайное предложение.
        """
        return self.faker.sentence()

    def password(self, length: int = 25) -> str:
        """
        Генерирует случайный пароль заданной длины

        :return: Случайный пароль.
        """
        return self.faker.password(length=length)


    def last_name(self, length: int | None = None) -> str:
        """
        Генерирует случайную фамилию.

        :return: Случайная фамилия.
        """
        if length is None:
             return self.faker.last_name()

        return self.faker.pystr(min_chars=length, max_chars=length)


    def first_name(self, length: int | None = None) -> str:
        """
        Генерирует случайное имя.

        :return: Случайное имя.
        """
        if length is None:
            return self.faker.first_name()

        return self.faker.pystr(min_chars=length, max_chars=length)


    def middle_name(self, length: int | None = None) -> str:
        """
        Генерирует случайное отчество/среднее имя.

        :return: Случайное отчество.
        """

        if length is None:
            return self.faker.first_name()

        return self.faker.pystr(min_chars=length, max_chars=length)


    def estimated_time(self) -> str:
        """
        Генерирует строку с предполагаемым временем (например, "2 weeks").

        :return: Строка с предполагаемым временем.
        """
        return f"{self.integer(1, 10)} weeks"

    def integer(self, start: int = 1, end: int = 100) -> int:
        """
        Генерирует случайное целое число в заданном диапазоне.

        :param start: Начало диапазона (включительно).
        :param end: Конец диапазона (включительно).
        :return: Случайное целое число.
        """
        return self.faker.random_int(start, end)

    def max_score(self) -> int:
        """
        Генерирует случайный максимальный балл в диапазоне от 50 до 100.

        :return: Случайный балл.
        """
        return self.integer(50, 100)

    def min_score(self) -> int:
        """
        Генерирует случайный минимальный балл в диапазоне от 1 до 30.

        :return: Случайный балл.
        """
        return self.integer(1, 30)




# Создаем экземпляр класса Fake с использованием Faker
fake = Fake(faker=Faker())