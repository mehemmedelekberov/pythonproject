def create_song(name, artist):
    return {
        "name": name,
        "artist": artist,
        "next": None,
        "prev": None
    }


head = None
current_playing = None


def add_song(name, artist):
    global head, current_playing
    new_song = create_song(name, artist)

    if head is None:
        head = new_song
        current_playing = new_song
        return

    current = head
    while current["next"] is not None:
        current = current["next"]

    current["next"] = new_song
    new_song["prev"] = current


def show_playlist():
    if head is None:
        print("Playlist is empty.")
        return
    current = head
    position = 1
    print("\n============= Playlist =============")
    while current is not None:
        name = current["name"]
        artist = current["artist"]
        print(f"{position}. {name} - {artist}")
        current = current["next"]
        position += 1


def search_song(name):
    current = head
    while current is not None:
        if current["name"].lower() == name.lower():
            song_name = current["name"]
            artist_name = current["artist"]
            print(f"Song found: {song_name} - {artist_name}")
            return
        current = current["next"]
    print("Song not found.")


def delete_song(name):
    global head, current_playing
    if head is None:
        print("Playlist is empty.")
        return

    current = head
    while current is not None:
        if current["name"].lower() == name.lower():
            if current == current_playing:
                current_playing = current["next"] or current["prev"]

            if current == head:
                head = current["next"]
                if head:
                    head["prev"] = None
            else:
                current["prev"]["next"] = current["next"]
                if current["next"]:
                    current["next"]["prev"] = current["prev"]

            print("Song deleted.")
            return
        current = current["next"]
    print("Song not found.")


def play_music():
    global current_playing
    if current_playing is None:
        print("No song to play.")
        return
    name = current_playing["name"]
    artist = current_playing["artist"]
    print(f"Now playing: {name} - {artist}")


def next_music():
    global current_playing
    if current_playing is None:
        print("Playlist is empty.")
        return
    if current_playing["next"] is not None:
        current_playing = current_playing["next"]
        play_music()
    else:
        print("Reached the end of the playlist.")


def prev_music():
    global current_playing
    if current_playing is None:
        print("Playlist is empty.")
        return
    if current_playing["prev"] is not None:
        current_playing = current_playing["prev"]
        play_music()
    else:
        print("This is the first song in the playlist.")


def show_current_status():
    if current_playing is None:
        print("Playlist is empty.")
        return

    curr_info = f"{current_playing['name']} - {current_playing['artist']}"

    if current_playing["prev"]:
        prev_info = f"{current_playing['prev']['name']} - {current_playing['prev']['artist']}"
    else:
        prev_info = "None"

    if current_playing["next"]:
        next_info = f"{current_playing['next']['name']} - {current_playing['next']['artist']}"
    else:
        next_info = "None"

    print("\n--- Current Player Status ---")
    print(f"Previous : {prev_info}")
    print(f"Current  : {curr_info}")
    print(f"Next     : {next_info}")
    print("-----------------------------\n")


def main():
    while True:
        print("\n=== MUSIC PLAYER MENU ===")
        print("1. Add Song")
        print("2. Show Playlist")
        print("3. Search Song")
        print("4. Delete Song")
        print("5. Play Music")
        print("6. Next Song")
        print("7. Previous Song")
        print("8. Current Status")
        print("0. Exit")

        choice = input("Select an option (0-8): ")

        if choice == "1":
            name = input("Enter song name: ")
            artist = input("Enter artist name: ")
            add_song(name, artist)
            print("Song added successfully!")
        elif choice == "2":
            show_playlist()
        elif choice == "3":
            name = input("Enter song name to search: ")
            search_song(name)
        elif choice == "4":
            name = input("Enter song name to delete: ")
            delete_song(name)
        elif choice == "5":
            play_music()
        elif choice == "6":
            next_music()
        elif choice == "7":
            prev_music()
        elif choice == "8":
            show_current_status()
        elif choice == "0":
            print("Exiting music player.")
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()