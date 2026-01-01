import streamlit as st
from personal_library.book_metadata import BookMetadataFetcher
from personal_library.camera import camera_input
from personal_library.book_detection import BookDetector
from personal_library.config import Config
from personal_library.session_manager import SessionManager
from personal_library.exporters import ExporterFactory
import json

def add_book(title: str, author: str):
    """Add a new book to books_to_process"""
    if not title:  # Skip empty titles
        return

    if 'books_to_process' not in st.session_state:
        st.session_state.books_to_process = []

    new_book = {"title": title, "author": author}
    st.session_state.books_to_process.append(new_book)

    # Clear the input fields by removing them from session state
    del st.session_state.new_title
    del st.session_state.new_author

def load_sample_books():
    """Load sample books into books_to_process"""
    sample_books = [
        {"title": "Principles", "author": "Ray Dalio"},
        {"title": "In the Realm of Hungry Ghosts", "author": "Gabor Mate"},
        {"title": "The Organized Mind", "author": "Daniel J. Levitin"}
    ]

    if 'books_to_process' not in st.session_state:
        st.session_state.books_to_process = []

    st.session_state.books_to_process.extend(sample_books)

def main():
    st.title("Personal Library Manager")

    # Initialize session manager
    session_mgr = SessionManager()

    # Sidebar for session management
    with st.sidebar:
        st.header("Session Management")

        # Save current session
        if st.session_state.get('processed_books') or st.session_state.get('unprocessed_books'):
            session_name = st.text_input("Session Name (optional)", placeholder="Auto-generated if empty")
            if st.button("💾 Save Session"):
                try:
                    filepath = session_mgr.save_session(
                        st.session_state.get('processed_books', []),
                        st.session_state.get('unprocessed_books', []),
                        session_name if session_name else None
                    )
                    st.success(f"Session saved!")
                except Exception as e:
                    st.error(f"Error saving session: {str(e)}")

        # Load session
        st.markdown("---")
        sessions = session_mgr.list_sessions()
        if sessions:
            st.subheader("Load Session")
            for session_info in sessions[:5]:  # Show last 5 sessions
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.text(f"{session_info['filename']}")
                    st.caption(f"📚 {session_info['total_books']} books | ✅ {session_info['success_rate']:.0f}%")
                with col2:
                    if st.button("Load", key=f"load_{session_info['filename']}"):
                        try:
                            data = session_mgr.load_session(session_info['filename'])
                            st.session_state.processed_books = data.get('processed_books', [])
                            st.session_state.unprocessed_books = data.get('unprocessed_books', [])
                            st.session_state.books_to_process = []
                            st.success("Session loaded!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error loading: {str(e)}")

    # Add mode selection at the top
    mode = st.radio("Mode", ["Manual Entry", "Camera Capture"], horizontal=True)

    # Initialize session state
    if 'books_to_process' not in st.session_state:
        st.session_state.books_to_process = []
    if 'processed_books' not in st.session_state:
        st.session_state.processed_books = []
    if 'detected_books' not in st.session_state:
        st.session_state.detected_books = []
    if 'unprocessed_books' not in st.session_state:
        st.session_state.unprocessed_books = []

    if mode == "Manual Entry":
        # Book input form
        with st.form(key='add_book_form'):
            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Book Title", key="new_title")
            with col2:
                author = st.text_input("Author", key="new_author")
            col3, col4 = st.columns(2)
            with col3:
                submit_button = st.form_submit_button(label='Add Book')
            with col4:
                sample_button = st.form_submit_button(label='Load Sample Books')

        if submit_button and title:  # Only add if title is not empty
            add_book(title, author)
        if sample_button:
            load_sample_books()

    else:
        # Camera capture mode
        # Get API key from environment or user input
        api_key = Config.ANTHROPIC_API_KEY
        if not api_key:
            api_key = st.text_input("Anthropic API Key", type="password",
                                   help="Set ANTHROPIC_API_KEY in .env file to avoid entering this each time")

        if api_key:
            img = camera_input()
            if img is not None:
                st.image(img)
                if st.button("Detect Books"):
                    detector = BookDetector(api_key)
                    results = detector.detect_books(img)

                    try:
                        st.session_state.detected_books = json.loads(results)['books']
                        st.json(results)  # Show the raw results
                    except json.JSONDecodeError:
                        st.error("Failed to parse detected books")

                # Only show add button if we have detected books
                if 'detected_books' in st.session_state and st.session_state.detected_books:
                    if st.button("Add Detected Books to Processing Queue"):
                        if 'books_to_process' not in st.session_state:
                            st.session_state.books_to_process = []
                        st.session_state.books_to_process.extend(st.session_state.detected_books)
                        st.success(f"Added {len(st.session_state.detected_books)} books to processing queue")
                        del st.session_state.detected_books

    # Process books section - moved outside mode selection
    if st.session_state.books_to_process:
        # Initialize our fetcher
        fetcher = BookMetadataFetcher()

        st.subheader("Books to Process")
        for idx, book in enumerate(st.session_state.books_to_process):
            st.write(f"### Book {idx + 1}: {book['title']} by {book['author']}")

            # Initialize search results for this book if needed
            results_key = f"results_{idx}"
            if results_key not in st.session_state:
                st.session_state[results_key] = fetcher.search_book(book["title"], book["author"])

            # Create selection options
            options = ["Select a book..."]
            options.extend([
                f"{result['volumeInfo']['title']} by {', '.join(result['volumeInfo'].get('authors', []))}"
                for result in st.session_state[results_key]
            ])

            # Selection dropdown
            selection = st.selectbox(
                "Choose the matching book:",
                options,
                key=f"selection_{idx}"
            )

            # Display selection
            if selection != "Select a book...":
                st.write(f"Selected: {selection}")

            st.markdown("---")  # Separator between books

        # Add a "Process Selections" button
        if st.button("Process All Selections"):
            # Process each selection
            unprocessed = []
            for idx, book in enumerate(st.session_state.books_to_process):
                selection_key = f"selection_{idx}"
                results_key = f"results_{idx}"

                if st.session_state[selection_key] == "Select a book...":
                    unprocessed.append(book)
                else:
                    # Find the selected result
                    selection = st.session_state[selection_key]
                    results = st.session_state[results_key]

                    # Find matching result
                    for result in results:
                        result_title = f"{result['volumeInfo']['title']} by {', '.join(result['volumeInfo'].get('authors', []))}"
                        if result_title == selection:
                            # Add to processed books
                            processed_book = fetcher.format_book_data(result)
                            st.session_state.processed_books.append(processed_book)
                            break

            # Store unprocessed books
            st.session_state.unprocessed_books = unprocessed

            # Clear books to process and their results
            for idx in range(len(st.session_state.books_to_process)):
                if f"results_{idx}" in st.session_state:
                    del st.session_state[f"results_{idx}"]
                if f"selection_{idx}" in st.session_state:
                    del st.session_state[f"selection_{idx}"]

            st.session_state.books_to_process = []

    # Display processed and unprocessed books
    if st.session_state.processed_books:
        st.subheader("Processed Books")
        for book in st.session_state.processed_books:
            st.write(f"✅ {book['title']} by {book['author']}")

        # Multi-format export section
        st.subheader("Export Options")

        export_formats = {
            'LibraryThing CSV': ('librarything', 'library_thing_import.csv', 'text/csv'),
            'Goodreads CSV': ('goodreads', 'goodreads_import.csv', 'text/csv'),
            'Notion CSV': ('notion', 'notion_import.csv', 'text/csv'),
            'JSON': ('json', 'library_export.json', 'application/json'),
            'Markdown': ('markdown', 'reading_list.md', 'text/markdown')
        }

        # Create export buttons in columns
        cols = st.columns(len(export_formats))
        for idx, (display_name, (format_key, filename, mime_type)) in enumerate(export_formats.items()):
            with cols[idx]:
                try:
                    exporter = ExporterFactory.get_exporter(format_key)
                    export_data = exporter.export(st.session_state.processed_books)
                    st.download_button(
                        label=display_name,
                        data=export_data,
                        file_name=filename,
                        mime=mime_type,
                        key=f"export_{format_key}"
                    )
                except Exception as e:
                    st.error(f"Error with {display_name}: {str(e)}")

    if st.session_state.unprocessed_books:
        st.subheader("Unprocessed Books")
        for book in st.session_state.unprocessed_books:
            st.write(f"❌ {book['title']} by {book['author']}")

if __name__ == "__main__":
    main()
