import tkinter as tk
from tkinter import messagebox, scrolledtext
import webbrowser
import requests
from bs4 import BeautifulSoup
import threading


class SiteScraperStuff:
    def __init__(self, root):
        self.root = root
        self.root.title("Prizrak's Python Prowler")
        self.movies = []

        # Sites to scrape
        self.sites = [
            "https://lightdl.xyz/",
            "https://mkvcinemas.how/",
            "https://pahe.ink/",
            "https://psa.wf/",
            "https://free-movies.to/",
            "https://vegamovies.menu/",
            "https://vidnaija.com.ng/"
        ]

        # Credits to me, Prizrak23
        self.note_text = "Made by Prizrak23 @ GitHub"

        # Dictionary to track clickable ranges and URLs
        self.link_ranges = {}
        # Counter for unique per-link tags
        self.link_count = 0

        self.setup_ui()

    def setup_ui(self):
        # Input label + entry
        tk.Label(self.root, text="Enter title(s):").pack(pady=(10, 0))

        self.movie_entry = tk.Entry(self.root, width=50)
        self.movie_entry.pack(pady=5)
        self.movie_entry.bind("<Return>", lambda e: self.add_movie())

        # Title button
        tk.Button(self.root, text="Add Title", command=self.add_movie).pack(pady=5)

        # List widget
        tk.Label(self.root, text="Titles to search:").pack(pady=(10, 0))

        self.movie_listbox = tk.Listbox(self.root, width=50, height=8)
        self.movie_listbox.pack(pady=5)

        # Done button to start search
        tk.Button(self.root, text="🔎", command=self.start_search).pack(pady=10)

        # Results label and scrolled text widget
        tk.Label(self.root, text="Search Results:").pack(pady=(10, 0))

        self.results_text = scrolledtext.ScrolledText(self.root, width=70, height=15, state='disabled')
        self.results_text.pack(pady=5)

        # Configure tag for clickable links (green + underline)
        self.results_text.tag_configure("link", foreground="green", underline=True)
        # Keep the existing tag_bind (general), unique tags will open URLs directly
        self.results_text.tag_bind("link", "<Button-1>", self.open_link)

        # credits to me, Prizrak23
        self.note_label = tk.Label(self.root, text=self.note_text, anchor="e", fg="#b00c00")
        self.note_label.pack(fill="x", side="bottom", pady=(5, 2))

    def add_movie(self):
        title = self.movie_entry.get().strip()
        if not title:
            messagebox.showwarning("404", "Enter something, you silly goose!")
            return

        if title.lower() == "done":
            self.start_search()
            return

        self.movies.append(title)
        self.movie_listbox.insert(tk.END, title)
        self.movie_entry.delete(0, tk.END)

    def search_movie(self, site, movie):
        try:
            query = site + "?s=" + movie.replace(" ", "+")
            response = requests.get(query, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            links = [a["href"] for a in soup.find_all("a", href=True) if movie.lower() in a.text.lower()]
            return links[:5] if links else [f"No results on {site}"]
        except Exception as e:
            return [f"Error searching {movie} on {site}: {str(e)}"]

    def start_search(self):
        if not self.movies:
            messagebox.showwarning("Nada", "Add a title first!")
            return

        # Run search in a background thread
        threading.Thread(target=self.run_search, daemon=True).start()

    def run_search(self):
        self.results_text.config(state='normal')
        self.results_text.delete(1.0, tk.END)
        self.link_ranges.clear()
        self.link_count = 0

        for movie in self.movies:
            self.results_text.insert(tk.END, f"Results for '{movie}':\n")
            for site in self.sites:
                results = self.search_movie(site, movie)
                self.results_text.insert(tk.END, f"From {site}:\n")
                for r in results:
                    if r.startswith("http"):
                        start_index = self.results_text.index(tk.END)
                        self.results_text.insert(tk.END, f"  {r}\n", "link")
                        end_index = self.results_text.index(tk.END)

                        # URL range storage (whatever that means, jeffrey)
                        self.link_ranges[(start_index, end_index)] = r

                        # Add a blank line after each valid result
                        self.results_text.insert(tk.END, "\n")
                        tag_name = f"link_tag_{self.link_count}"
                        self.link_count += 1
                        # add the unique tag to the same range (styling is from "link")
                        self.results_text.tag_add(tag_name, start_index, end_index)
                        # bind the unique tag to open the correct URL
                        self.results_text.tag_bind(tag_name, "<Button-1>", lambda e, url=r: webbrowser.open(url))
                        # optional: show hand cursor when hovering that tag
                        self.results_text.tag_bind(tag_name, "<Enter>", lambda e: self.results_text.config(cursor="hand2"))
                        self.results_text.tag_bind(tag_name, "<Leave>", lambda e: self.results_text.config(cursor=""))
                    else:
                        self.results_text.insert(tk.END, f"  {r}\n\n")
                self.results_text.insert(tk.END, "\n")

            self.results_text.insert(tk.END, "\n")

        self.results_text.config(state='disabled')
        self.clear_input()

    def open_link(self, event):
        # General backup handler (keeps backward compatibility)
        index = self.results_text.index(f"@{event.x},{event.y}")
        for (start, end), url in self.link_ranges.items():
            if self.results_text.compare(start, "<=", index) and self.results_text.compare(index, "<", end):
                webbrowser.open(url)
                break

    def clear_input(self):
        self.movies.clear()
        self.movie_listbox.delete(0, tk.END)
        self.movie_entry.delete(0, tk.END)
        self.movie_entry.focus()


def main():
    root = tk.Tk()
    app = SiteScraperStuff(root)
    root.mainloop()


if __name__ == "__main__":
    main()
