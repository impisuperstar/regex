import csv
import re
from collections import defaultdict


class Employes:
    def __init__(self, surname='-', firstname='-', lastname='-', work='-', position='-', phone='-', email='-'):
        self.surname = surname
        self.firstname = firstname
        self.lastname = lastname
        self.work = work
        self.position = position
        self.phone = self._format_phone(phone)
        self.email = email

    def _format_phone(self, phone):
        if not phone or phone == '-':
            return '-'

        original = phone
        phone = phone.strip()

        extension = ''
        ext_match = re.search(
            r'(доб|доб\.|добавочный|ext|extension)[\s.:]*(\d+)', phone, re.IGNORECASE)
        if ext_match:
            extension = f" доб.{ext_match.group(2)}"
            phone = re.sub(
                r'(доб|доб\.|добавочный|ext|extension)[\s.:]*\d+', '', phone, flags=re.IGNORECASE)

        digits = re.sub(r'\D', '', phone)

        if len(digits) == 11:
            if digits.startswith('8'):
                digits = '7' + digits[1:]
            formatted = f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
        elif len(digits) == 10:
            formatted = f"+7({digits[0:3]}){digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
        elif len(digits) == 7:
            formatted = f"+7(495){digits[0:3]}-{digits[3:5]}-{digits[5:7]}"
        else:
            print(f"Не удалось распознать телефон: {original}")
            return original

        return formatted + extension

    @classmethod
    def from_csv_row(cls, row):
        name_field = row[:3]
        full_name = ' '.join(name_field).strip().split()

        if len(full_name) == 3:
            surname, firstname, lastname = full_name
        elif len(full_name) == 2:
            surname, firstname = full_name
            lastname = '-'
        elif len(full_name) == 1:
            surname = full_name[0]
            firstname = '-'
            lastname = '-'
        else:
            surname = firstname = lastname = '-'

        work = row[3] if len(row) > 3 and row[3] else '-'
        position = row[4] if len(row) > 4 and row[4] else '-'
        phone = row[5] if len(row) > 5 and row[5] else '-'
        email = row[6] if len(row) > 6 and row[6] else '-'

        return cls(surname, firstname, lastname, work, position, phone, email)

    def merge(self, other):
        lastname = self.lastname if self.lastname != '-' else other.lastname
        work = self.work if self.work != '-' else other.work
        position = self.position if self.position != '-' else other.position
        raw_phone = self.phone if self.phone != '-' else other.phone
        phone = self._format_phone(raw_phone)
        email = self.email if self.email != '-' else other.email

        return Employes(
            surname=self.surname,
            firstname=self.firstname,
            lastname=lastname,
            work=work,
            position=position,
            phone=phone,
            email=email
        )

    def __eq__(self, other):
        if not isinstance(other, Employes):
            return False
        return (self.surname == other.surname and
                self.firstname == other.firstname)

    def __hash__(self):
        return hash((self.surname, self.firstname))

    def __str__(self):
        return f"{self.surname} {self.firstname} {self.lastname} | {self.position} @ {self.work} | тел:{self.phone} | email:{self.email}"

    def to_list(self):
        return [self.surname, self.firstname, self.lastname,
                self.work, self.position, self.phone, self.email]


with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

employees = defaultdict(list)

for contact in contacts_list[1:]:
    emp = Employes.from_csv_row(contact)
    employees[(emp.surname, emp.firstname)].append(emp)

unique_employees = []

for emp_list in employees.values():
    if len(emp_list) == 1:
        unique_employees.append(emp_list[0])
    else:
        merged = emp_list[0]
        for emp in emp_list[1:]:
            merged = merged.merge(emp)
        unique_employees.append(merged)


for emp in unique_employees:
    print(emp)

with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerow(contacts_list[0])
    for emp in unique_employees:
        datawriter.writerow(emp.to_list())
