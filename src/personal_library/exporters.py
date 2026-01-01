import json
from typing import List, Dict
from datetime import datetime

class BaseExporter:
    """Base class for book exporters"""

    def export(self, books: List[Dict]) -> str:
        """Export books to format-specific string"""
        raise NotImplementedError


class LibraryThingExporter(BaseExporter):
    """Export books in LibraryThing CSV format"""

    def export(self, books: List[Dict]) -> str:
        """Generate LibraryThing-compatible CSV"""
        csv_data = "TITLE,AUTHOR (last, first),DATE,ISBN,PUBLICATION INFO,TAGS,RATING,REVIEW,DATE READ,PAGE COUNT,CALL NUMBER\n"

        for book in books:
            # Handle author name formatting
            author_parts = book['author'].split(', ')
            if len(author_parts) == 1:
                author_parts = book['author'].split(' ')
            author = f"{author_parts[-1]}, {' '.join(author_parts[:-1])}" if author_parts else ""

            # Create publication info
            pub_info = f"{book.get('publisher', '')} ({book.get('publish_date', '')}), {book.get('number_of_pages', '')} pages"

            # Create CSV row
            row = [
                book.get('title', ''),
                author,
                book.get('publish_date', ''),
                book.get('isbn', ''),
                pub_info,
                '',  # TAGS
                '0',  # RATING
                '',  # REVIEW
                '',  # DATE READ
                str(book.get('number_of_pages', '')),
                ''  # CALL NUMBER
            ]
            # Add escaped row to CSV data
            csv_data += ','.join(f'"{str(field)}"' for field in row) + '\n'

        return csv_data


class GoodreadsExporter(BaseExporter):
    """Export books in Goodreads CSV format"""

    def export(self, books: List[Dict]) -> str:
        """Generate Goodreads-compatible CSV"""
        csv_data = "Title,Author,ISBN,ISBN13,My Rating,Average Rating,Publisher,Binding,Number of Pages,Year Published,Original Publication Year,Date Read,Date Added,Bookshelves,My Review\n"

        for book in books:
            isbn = book.get('isbn', '')
            isbn13 = isbn if len(isbn) == 13 else ''
            isbn10 = isbn if len(isbn) == 10 else ''

            row = [
                book.get('title', ''),
                book.get('author', ''),
                isbn10,
                isbn13,
                '0',  # My Rating
                '',   # Average Rating
                book.get('publisher', ''),
                '',   # Binding
                str(book.get('number_of_pages', '')),
                book.get('publish_date', '').split('-')[0] if book.get('publish_date') else '',  # Year
                '',   # Original Publication Year
                '',   # Date Read
                datetime.now().strftime('%Y/%m/%d'),  # Date Added
                'to-read',  # Bookshelves
                ''    # My Review
            ]
            csv_data += ','.join(f'"{str(field)}"' for field in row) + '\n'

        return csv_data


class JSONExporter(BaseExporter):
    """Export books in JSON format"""

    def export(self, books: List[Dict]) -> str:
        """Generate JSON export with metadata"""
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "total_books": len(books),
            "books": books
        }
        return json.dumps(export_data, indent=2, ensure_ascii=False)


class MarkdownExporter(BaseExporter):
    """Export books as Markdown reading list"""

    def export(self, books: List[Dict]) -> str:
        """Generate Markdown formatted book list"""
        md = f"# Personal Library\n\n"
        md += f"*Exported: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n"
        md += f"**Total Books:** {len(books)}\n\n"
        md += "---\n\n"

        for idx, book in enumerate(books, 1):
            md += f"## {idx}. {book.get('title', 'Unknown Title')}\n\n"
            md += f"- **Author:** {book.get('author', 'Unknown')}\n"
            md += f"- **ISBN:** {book.get('isbn', 'N/A')}\n"
            md += f"- **Publisher:** {book.get('publisher', 'Unknown')}\n"
            md += f"- **Published:** {book.get('publish_date', 'Unknown')}\n"
            md += f"- **Pages:** {book.get('number_of_pages', 'Unknown')}\n"
            md += f"\n---\n\n"

        return md


class NotionExporter(BaseExporter):
    """Export books in Notion-friendly CSV format"""

    def export(self, books: List[Dict]) -> str:
        """Generate Notion database import CSV"""
        csv_data = "Title,Author,ISBN,Publisher,Publication Date,Pages,Status\n"

        for book in books:
            row = [
                book.get('title', ''),
                book.get('author', ''),
                book.get('isbn', ''),
                book.get('publisher', ''),
                book.get('publish_date', ''),
                str(book.get('number_of_pages', '')),
                'To Read'  # Default status
            ]
            csv_data += ','.join(f'"{str(field)}"' for field in row) + '\n'

        return csv_data


class ExporterFactory:
    """Factory for creating exporters"""

    _exporters = {
        'librarything': LibraryThingExporter,
        'goodreads': GoodreadsExporter,
        'json': JSONExporter,
        'markdown': MarkdownExporter,
        'notion': NotionExporter
    }

    @classmethod
    def get_exporter(cls, format_name: str) -> BaseExporter:
        """Get exporter instance by format name"""
        exporter_class = cls._exporters.get(format_name.lower())
        if not exporter_class:
            raise ValueError(f"Unknown export format: {format_name}")
        return exporter_class()

    @classmethod
    def available_formats(cls) -> List[str]:
        """Get list of available export formats"""
        return list(cls._exporters.keys())
