def create_song(name, artist):
    return {
        "name": name,
        "artist": artist,
        "next": None
    }


head = None


def add_song(name, artist):
    global head
    new_song = create_song(name, artist)
    if head is None:
        head = new_song
        return
    current = head
    while current["next"] is not None:
        current = current["next"]
    current["next"] = new_song


def show_playlist():
    if head is None:
        print("Playlist is empty")
        return
    current = head
    position = 1
    print("\n=============Playlist =============")
    while current is not None:
        print(f"{position}. {current["name"]} - {current["artist"]}")
        current = current["next"]
        position += 1


def search_song(name):
    current = head
    while current is not None:
        if current["name"].lower() == name.lower():
            print(f"Song found : {current["name"]} - {current["artist"]}")
            return
        current = current["next"]
    print("Song not found.")


def delete_song(name):
    global head
    if head is None:
        print("Playlist is empty.")
        return
    if head["name"].lower() == name.lower():
        head = head["next"]
        print("Song deleted")
        return
    current = head
    while current["next"] is not None:
        if current["next"]["name"].lower() == name.lower():
            current["next"] = current["next"]["next"]
            print("Song deleted")
            return
        current = current["next"]
    print("Song not found")




