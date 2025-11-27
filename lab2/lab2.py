import sys
from pymongo import MongoClient

client = MongoClient('localhost', 27017)
db = client.lab2

publisher = db.publisher
author = db.author
book = db.book

def add_publisher():
    name = input("name: ")
    result = publisher.insert_one({"name":name})
    print("Видавництво додано з id:", result.inserted_id)

def add_author():
    first = input("first name: " )
    last = input("last name: " )
    result = author.insert_one({
        "first_name":first,
        "last_name":last
        })
    print("Автора додано з id:", result.inserted_id)

def add_book():
   from bson.objectid import ObjectId

   print("\nСписок видавництв:")
   for p in publisher.find():
        print(p["_id"], "-", p["name"])

   name = input("\nВведіть назву видавництва: ")

   matches = list(publisher.find({"name": name}))

   if len(matches) == 0:
        print("Видавця не знайдено!")
        return

   elif len(matches) == 1:
        pub_id = matches[0]["_id"]
        print(f"Знайдено видавця: {matches[0]['name']} (ID: {pub_id})")

   else:
        print("\nЗнайдено кілька видавців із такою назвою:")
        for i, p in enumerate(matches, start=1):
            print(f"{i}) {p['_id']} - {p['name']}")

        choice = int(input("Оберіть номер видавця: "))
        pub_id = matches[choice - 1]["_id"]
    
   print("\nСписок авторів:")
   for a in author.find():
        print(a["_id"], "-", a["first_name"], a["last_name"])
   last = input("\nВведіть прізвище автора (або кілька через кому): ")
   last_names = [l.strip() for l in last.split(",")]

   author_obj_ids = []

   for lname in last_names:
        authors = list(author.find({"last_name": lname}))

        if len(authors) == 0:
            print(f"Автора з прізвищем '{lname}' не знайдено!")
            continue

        elif len(authors) == 1:
            a = authors[0]
            print(f"Автор знайдений автоматично: {a['first_name']} {a['last_name']}")
            author_obj_ids.append(a["_id"])

        else:
            print(f"\nКілька авторів із прізвищем '{lname}':")
            for i, a in enumerate(authors, start=1):
                print(f"{i}) {a['_id']} - {a['first_name']} {a['last_name']}")

            num = int(input("Оберіть номер автора: "))
            author_obj_ids.append(authors[num - 1]["_id"])

   title = input("Введіть назву книги: ")
   year = int(input("Введіть рік видання: "))

   result = book.insert_one({
        "title": title,
        "year": year,
        "publisher_id": pub_id,
        "author_ids": author_obj_ids
    })

   print("Книгу додано з id:", result.inserted_id)

def read_publisher():
    print("\n=== Список видавців ===")
    for p in publisher.find().sort("name", 1):
        print(f"ID: {p['_id']} - Назва: {p['name']}")

def read_author():
    print("\n=== Список авторів ===")
    for a in author.find().sort("last_name", 1):    
        print(f"ID: {a['_id']} - {a['first_name']} {a['last_name']}")

def read_book():
    from bson.objectid import ObjectId
    
    print("\n=== Список книг ===")
    for b in book.find().sort("title",1):
       
        pub = publisher.find_one({"_id": b["publisher_id"]})
        pub_name = pub["name"] if pub else "Невідомо"

        authors_list = []
        for aid in b["author_ids"]:
            a = author.find_one({"_id": aid})
            if a:
                authors_list.append(f"{a['first_name']} {a['last_name']}")
        authors_str = ", ".join(authors_list) if authors_list else "Невідомо"

        print(f"ID: {b['_id']} - Назва: {b['title']} ({b['year']}), Видавець: {pub_name}, Автори: {authors_str}")

def edit_publisher():
    name = input("Введіть назву видавця для редагування: ")
    matches = list(publisher.find({"name": name}))

    if len(matches) == 0:
        print("Видавця не знайдено!")
        return
    elif len(matches) > 1:
        print("Знайдено кілька видавців із такою назвою:")
        for i, p in enumerate(matches, start=1):
            print(f"{i}) {p['_id']} - {p['name']}")
        choice = int(input("Оберіть номер видавця: "))
        pub_id = matches[choice - 1]["_id"]
    else:
        pub_id = matches[0]["_id"]

    new_name = input("Введіть нову назву видавця: ")
    result = publisher.update_one({"_id": pub_id}, {"$set": {"name": new_name}})
    if result.modified_count > 0:
        print("Видавець успішно оновлений!")
    else:
        print("Зміни не внесено.")

def edit_author():
    last_name = input("Введіть прізвище автора для редагування: ")
    matches = list(author.find({"last_name": last_name}))

    if len(matches) == 0:
        print("Автор не знайдений!")
        return
    elif len(matches) > 1:
        print("Знайдено кілька авторів із таким прізвищем:")
        for i, a in enumerate(matches, start=1):
            print(f"{i}) {a['_id']} - {a['first_name']} {a['last_name']}")
        choice = int(input("Оберіть номер автора: "))
        author_id = matches[choice - 1]["_id"]
    else:
        author_id = matches[0]["_id"]

    new_first = input("Введіть нове ім'я: ")
    new_last = input("Введіть нове прізвище: ")

    result = author.update_one(
        {"_id": author_id},
        {"$set": {"first_name": new_first, "last_name": new_last}}
    )

    if result.modified_count > 0:
        print("Автор успішно оновлений!")
    else:
        print("Зміни не внесено.")

def edit_book():
    title = input("Введіть назву книги для редагування: ")
    matches = list(book.find({"title": title}))

    if len(matches) == 0:
        print("Книга не знайдена!")
        return
    elif len(matches) > 1:
        print("Знайдено кілька книг із такою назвою:")
        for i, b in enumerate(matches, start=1):
            print(f"{i}) {b['_id']} - {b['title']} ({b['year']})")
        choice = int(input("Оберіть номер книги: "))
        book_id = matches[choice - 1]["_id"]
    else:
        book_id = matches[0]["_id"]

    new_title = input("Введіть нову назву книги: ")
    new_year = int(input("Введіть новий рік видання: "))

    print("\nСписок видавців:")
    for p in publisher.find():
        print(f"{p['_id']} - {p['name']}")
    pub_name = input("Введіть назву видавця: ")
    pub_matches = list(publisher.find({"name": pub_name}))
    if len(pub_matches) == 0:
        print("Видавця не знайдено! Використовується попередній.")
        pub_id = matches[0]["publisher_id"]
    else:
        pub_id = pub_matches[0]["_id"]

    print("\nСписок авторів:")
    for a in author.find():
        print(f"{a['_id']} - {a['first_name']} {a['last_name']}")
    last_names = input("Введіть прізвища авторів через кому: ").split(",")
    author_ids = []
    for lname in last_names:
        lname = lname.strip()
        a_matches = list(author.find({"last_name": lname}))
        if a_matches:
            author_ids.append(a_matches[0]["_id"])

    result = book.update_one(
        {"_id": book_id},
        {"$set": {"title": new_title, "year": new_year, "publisher_id": pub_id, "author_ids": author_ids}}
    )

    if result.modified_count > 0:
        print("Книгу успішно оновлено!")
    else:
        print("Зміни не внесено.")

def delete_publisher():
    print("\nСписок видавців:")
    for p in publisher.find():
        print(p["_id"], "-", p["name"])

    name = input("Введіть назву видавця для видалення: ")
    matches = list(publisher.find({"name": name}))

    if len(matches) == 0:
        print("Видавця не знайдено!")
        return

    elif len(matches) == 1:
        pub = matches[0]
    else:
        print("\nЗнайдено кілька видавців із такою назвою:")
        for i, p in enumerate(matches, start=1):
            print(f"{i}) {p['_id']} - {p['name']}")
        choice = int(input("Оберіть номер видавця: "))
        pub = matches[choice - 1]

    deleted_books = book.delete_many({"publisher_id": pub["_id"]})
    print(f"Видалено {deleted_books.deleted_count} книг цього видавця.")

    publisher.delete_one({"_id": pub["_id"]})
    print(f"Видавець '{pub['name']}' видалений.")

def delete_author():
    print("\nСписок авторів:")
    for a in author.find():
        print(a["_id"], "-", a["first_name"], a["last_name"])

    last = input("Введіть прізвище автора для видалення: ")
    matches = list(author.find({"last_name": last}))

    if len(matches) == 0:
        print("Автора не знайдено!")
        return

    elif len(matches) == 1:
        auth = matches[0]
    else:
        print("\nЗнайдено кілька авторів із таким прізвищем:")
        for i, a in enumerate(matches, start=1):
            print(f"{i}) {a['_id']} - {a['first_name']} {a['last_name']}")
        choice = int(input("Оберіть номер автора: "))
        auth = matches[choice - 1]

    updated = book.update_many(
        {"author_ids": auth["_id"]},
        {"$pull": {"author_ids": auth["_id"]}}
    )
    print(f"Автор видалений з {updated.modified_count} книг.")

    author.delete_one({"_id": auth["_id"]})
    print(f"Автор '{auth['first_name']} {auth['last_name']}' видалений.")

def delete_book():
    print("\nСписок книг:")
    for b in book.find():
        print(b["_id"], "-", b["title"])

    title = input("Введіть назву книги для видалення: ")
    matches = list(book.find({"title": title}))

    if len(matches) == 0:
        print("Книгу не знайдено!")
        return

    elif len(matches) == 1:
        b = matches[0]
    else:
        print("\nЗнайдено кілька книг із такою назвою:")
        for i, b in enumerate(matches, start=1):
            print(f"{i}) {b['_id']} - {b['title']}")
        choice = int(input("Оберіть номер книги: "))
        b = matches[choice - 1]

    book.delete_one({"_id": b["_id"]})
    print(f"Книга '{b['title']}' видалена.")

while True:

    print("\n=== Головне меню ===")
    print("1) Читати")
    print("2) Додати")
    print("3) Редагувати")
    print("4) Видалити")
    print("0) Вихід")

    main_choice = input("Ваш вибір: ")

    if main_choice == "1":
        while True:
            print("\n=== Меню читання ===")
            print("1) Читати видавця")
            print("2) Читати автора")
            print("3) Читати книгу")
            print("0) Вихід")

            read_choice = input("Ваш вибір: ")

            if read_choice == "1":
                read_publisher()
            elif read_choice == "2":
                read_author()
            elif read_choice == "3":
                read_book()
            elif read_choice == "0":
                break
            else:
                print("Помилка вибору!")

    elif main_choice == "2":
        while True:
            print("\n=== Меню додати ===")
            print("1) Додати видавця")
            print("2) Додати автора")
            print("3) Додати книгу")
            print("0) Вихід")

            add_choice = input("Ваш вибір: ")

            if add_choice == "1":
                add_publisher()
            elif add_choice == "2":
                add_author()
            elif add_choice == "3":
                add_book()
            elif add_choice == "0":
                break
            else:
                print("Помилка вибору!")
    elif main_choice == "3":
        while True:
            print("\n=== Меню редагування ===")
            print("1) Редагувати видавця")
            print("2) Редагувати автора")
            print("3) Редагувати книгу")
            print("0) Вихід")

            edit_choice = input("Ваш вибір: ")

            if edit_choice == "1":
                edit_publisher()
            elif edit_choice == "2":
                edit_author()
            elif edit_choice == "3":
                edit_book()
            elif edit_choice == "0":
                break
            else:
                print("Помилка вибору!")
    elif main_choice == "4":
        while True:
            print("\n=== Меню видалення ===")
            print("1) Видалити видавця")
            print("2) Видалити автора")
            print("3) Видалити книгу")
            print("0) Вихід")

            delete_choice = input("Ваш вибір: ")

            if delete_choice == "1":
                delete_publisher()
            elif delete_choice == "2":
                delete_author()
            elif delete_choice == "3":
                delete_book()
            elif delete_choice == "0":
                break
            else:
                print("Помилка вибору!")
    elif main_choice == "0":
        break