while True:
    print(
        "Привет, что будешь делать? 1 — хочу найти, 2 — хочу добавить, 3 — хочу домой срочно"
    )
    choice = input("Твой выбор сейчас решающий: ")

    if choice == "1":
        with open("notes.txt", "r", encoding="utf-8") as file:
            content = file.read()

        notes = content.split("---")

        search_word = input("Введи слово для поиска: ")
        search_word = search_word.lower()

        counter = 0
        for note in notes:
            note = note.strip()
            if note and search_word in note.lower():
                counter += 1
                print(note)
                print("---")
        print(f"Количество заметок, содержащих слово '{search_word}': {counter}")

    elif choice == "2":
        new_note = input("Введи текст заметки: ")
        with open("notes.txt", "a", encoding="utf-8") as file:
            file.write("---\n")
            file.write(new_note + "\n")
        print("Заметка теперь тут, ура!")
    elif choice == "3":
        print("Всё! Пока!")
        break

    else:
        print("Не понимаю ничего, введи 1, 2 или 3.")
