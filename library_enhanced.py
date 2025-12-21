"""
🏛️ DELHI LIBRARY MANAGEMENT SYSTEM
A modern, feature-rich library management system built with Python OOP principles.
Enhanced with better UI, data validation, and informative features.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import json
from enum import Enum


class BookStatus(Enum):
    """Enum for book availability status"""
    AVAILABLE = "Available"
    BORROWED = "Borrowed"
    RESERVED = "Reserved"


class Book:
    """Represents a book in the library"""
    
    def __init__(self, book_id: str, title: str, author: str, genre: str, year: int):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.genre = genre
        self.year = year
        self.status = BookStatus.AVAILABLE
        self.borrowed_by = None
        self.borrowed_date = None
        self.due_date = None
    
    def __str__(self) -> str:
        return f"📚 {self.title} by {self.author} ({self.year}) - {self.status.value}"
    
    def __repr__(self) -> str:
        return f"Book(id={self.book_id}, title='{self.title}', author='{self.author}')"


class Member:
    """Represents a library member"""
    
    def __init__(self, member_id: str, name: str, email: str):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.borrowed_books: List[str] = []
        self.membership_date = datetime.now()
        self.membership_active = True
    
    def __str__(self) -> str:
        return f"👤 {self.name} (ID: {self.member_id}) - Books Borrowed: {len(self.borrowed_books)}"
    
    def borrow_limit_exceeded(self) -> bool:
        """Check if member has reached borrowing limit (max 5 books)"""
        return len(self.borrowed_books) >= 5


class Library:
    """Main Library class managing books and member operations"""
    
    LOAN_PERIOD_DAYS = 14
    FINE_PER_DAY = 5  # ₹ per day
    
    def __init__(self, library_name: str):
        self.library_name = library_name
        self.books: Dict[str, Book] = {}
        self.members: Dict[str, Member] = {}
        self.loan_history: List[Dict] = []
    
    def add_book(self, book: Book) -> bool:
        """Add a new book to the library"""
        if book.book_id in self.books:
            print(f"❌ Book with ID {book.book_id} already exists!")
            return False
        self.books[book.book_id] = book
        print(f"✅ Book added successfully: {book.title}")
        return True
    
    def register_member(self, member: Member) -> bool:
        """Register a new library member"""
        if member.member_id in self.members:
            print(f"❌ Member with ID {member.member_id} already registered!")
            return False
        self.members[member.member_id] = member
        print(f"✅ Member registered successfully: {member.name}")
        return True
    
    def display_available_books(self) -> None:
        """Display all available books"""
        available_books = [book for book in self.books.values() 
                          if book.status == BookStatus.AVAILABLE]
        
        if not available_books:
            print("\n❌ No books available at the moment!\n")
            return
        
        print(f"\n{'='*80}")
        print(f"📖 AVAILABLE BOOKS ({len(available_books)} out of {len(self.books)})")
        print(f"{'='*80}\n")
        
        for idx, book in enumerate(available_books, 1):
            print(f"{idx}. {book.title}")
            print(f"   Author: {book.author} | Year: {book.year} | Genre: {book.genre}")
            print(f"   ID: {book.book_id}\n")
        
        print(f"{'='*80}\n")
    
    def display_all_books(self) -> None:
        """Display all books with their status"""
        if not self.books:
            print("\n❌ Library is empty!\n")
            return
        
        print(f"\n{'='*80}")
        print(f"📚 ALL BOOKS IN LIBRARY ({len(self.books)} total)")
        print(f"{'='*80}\n")
        
        for idx, book in enumerate(self.books.values(), 1):
            status_icon = "✅" if book.status == BookStatus.AVAILABLE else "🔴"
            print(f"{idx}. {status_icon} {book.title}")
            print(f"   Author: {book.author} | Genre: {book.genre} | Year: {book.year}")
            print(f"   Status: {book.status.value}", end="")
            
            if book.borrowed_by:
                print(f" (by {book.borrowed_by})")
            else:
                print()
            print(f"   ID: {book.book_id}\n")
        
        print(f"{'='*80}\n")
    
    def borrow_book(self, member_id: str, book_id: str) -> bool:
        """Borrow a book from the library"""
        # Validate member
        if member_id not in self.members:
            print(f"❌ Member ID '{member_id}' not found!")
            return False
        
        member = self.members[member_id]
        
        if not member.membership_active:
            print(f"❌ {member.name}'s membership is inactive!")
            return False
        
        # Check borrow limit
        if member.borrow_limit_exceeded():
            print(f"❌ {member.name} has reached the borrowing limit (5 books max)!")
            return False
        
        # Validate book
        if book_id not in self.books:
            print(f"❌ Book ID '{book_id}' not found in library!")
            return False
        
        book = self.books[book_id]
        
        # Check book availability
        if book.status != BookStatus.AVAILABLE:
            print(f"❌ '{book.title}' is currently unavailable (Status: {book.status.value})")
            return False
        
        # Process borrowing
        book.status = BookStatus.BORROWED
        book.borrowed_by = member.name
        book.borrowed_date = datetime.now()
        book.due_date = datetime.now() + timedelta(days=self.LOAN_PERIOD_DAYS)
        
        member.borrowed_books.append(book_id)
        
        self.loan_history.append({
            'member_id': member_id,
            'member_name': member.name,
            'book_id': book_id,
            'book_title': book.title,
            'borrowed_date': book.borrowed_date.strftime("%d-%m-%Y %H:%M"),
            'due_date': book.due_date.strftime("%d-%m-%Y"),
            'returned_date': None
        })
        
        print(f"\n✅ BOOK ISSUED SUCCESSFULLY!")
        print(f"{'─'*60}")
        print(f"📚 Book: {book.title}")
        print(f"👤 Member: {member.name}")
        print(f"📅 Borrowed Date: {book.borrowed_date.strftime('%d-%m-%Y')}")
        print(f"📅 Due Date: {book.due_date.strftime('%d-%m-%Y')}")
        print(f"⏳ Return Period: {self.LOAN_PERIOD_DAYS} days")
        print(f"{'─'*60}\n")
        
        return True
    
    def return_book(self, member_id: str, book_id: str) -> bool:
        """Return a borrowed book to the library"""
        # Validate member and book
        if member_id not in self.members:
            print(f"❌ Member ID '{member_id}' not found!")
            return False
        
        member = self.members[member_id]
        
        if book_id not in self.books:
            print(f"❌ Book ID '{book_id}' not found in library!")
            return False
        
        book = self.books[book_id]
        
        # Check if member borrowed this book
        if book_id not in member.borrowed_books:
            print(f"❌ {member.name} did not borrow '{book.title}'!")
            return False
        
        # Calculate fine if overdue
        return_date = datetime.now()
        fine = 0
        
        if return_date > book.due_date:
            days_late = (return_date - book.due_date).days
            fine = days_late * self.FINE_PER_DAY
            print(f"⚠️  Book returned {days_late} days late!")
            print(f"💰 Fine: ₹{fine}\n")
        
        # Process return
        book.status = BookStatus.AVAILABLE
        book.borrowed_by = None
        book.borrowed_date = None
        book.due_date = None
        
        member.borrowed_books.remove(book_id)
        
        # Update loan history
        for record in self.loan_history:
            if record['member_id'] == member_id and record['book_id'] == book_id and record['returned_date'] is None:
                record['returned_date'] = return_date.strftime("%d-%m-%Y %H:%M")
        
        print(f"\n✅ BOOK RETURNED SUCCESSFULLY!")
        print(f"{'─'*60}")
        print(f"📚 Book: {book.title}")
        print(f"👤 Member: {member.name}")
        print(f"📅 Returned Date: {return_date.strftime('%d-%m-%Y')}")
        
        if fine > 0:
            print(f"💰 Fine Amount: ₹{fine}")
        else:
            print(f"✨ No late fee - Returned on time!")
        
        print(f"{'─'*60}\n")
        
        return True
    
    def donate_book(self, title: str, author: str, genre: str, year: int) -> bool:
        """Accept a book donation"""
        book_id = f"DONATED_{len(self.books) + 1}"
        new_book = Book(book_id, title, author, genre, year)
        
        if self.add_book(new_book):
            print(f"\n🎁 DONATION RECEIVED!")
            print(f"{'─'*60}")
            print(f"📚 Book: {title}")
            print(f"👨‍💻 Author: {author}")
            print(f"✨ Thank you for your generous donation!")
            print(f"{'─'*60}\n")
            return True
        
        return False
    
    def display_member_info(self, member_id: str) -> None:
        """Display member information and borrowed books"""
        if member_id not in self.members:
            print(f"❌ Member ID '{member_id}' not found!")
            return
        
        member = self.members[member_id]
        
        print(f"\n{'='*80}")
        print(f"👤 MEMBER INFORMATION")
        print(f"{'='*80}\n")
        print(f"Name: {member.name}")
        print(f"Member ID: {member.member_id}")
        print(f"Email: {member.email}")
        print(f"Membership Date: {member.membership_date.strftime('%d-%m-%Y')}")
        print(f"Status: {'🟢 Active' if member.membership_active else '🔴 Inactive'}")
        print(f"Books Borrowed: {len(member.borrowed_books)}/5\n")
        
        if member.borrowed_books:
            print("Currently Borrowed Books:")
            print("─" * 80)
            for idx, book_id in enumerate(member.borrowed_books, 1):
                book = self.books[book_id]
                days_remaining = (book.due_date - datetime.now()).days
                status_icon = "✅" if days_remaining > 0 else "⚠️"
                print(f"{idx}. {status_icon} {book.title}")
                print(f"   Due Date: {book.due_date.strftime('%d-%m-%Y')} (in {days_remaining} days)")
        else:
            print("No books currently borrowed!")
        
        print(f"\n{'='*80}\n")
    
    def generate_library_stats(self) -> None:
        """Display library statistics"""
        available_count = sum(1 for book in self.books.values() 
                            if book.status == BookStatus.AVAILABLE)
        borrowed_count = sum(1 for book in self.books.values() 
                           if book.status == BookStatus.BORROWED)
        
        print(f"\n{'='*80}")
        print(f"📊 LIBRARY STATISTICS")
        print(f"{'='*80}\n")
        print(f"Total Books: {len(self.books)}")
        print(f"✅ Available: {available_count}")
        print(f"🔴 Borrowed: {borrowed_count}")
        print(f"Total Members: {len(self.members)}")
        print(f"Total Transactions: {len(self.loan_history)}\n")
        
        if self.members:
            active_members = sum(1 for member in self.members.values() 
                               if member.membership_active)
            print(f"🟢 Active Members: {active_members}/{len(self.members)}\n")
        
        print(f"{'='*80}\n")
    
    def search_books(self, search_term: str, search_by: str = "title") -> None:
        """Search books by title, author, or genre"""
        search_term = search_term.lower()
        results = []
        
        for book in self.books.values():
            if search_by == "title" and search_term in book.title.lower():
                results.append(book)
            elif search_by == "author" and search_term in book.author.lower():
                results.append(book)
            elif search_by == "genre" and search_term in book.genre.lower():
                results.append(book)
        
        if not results:
            print(f"\n❌ No books found matching '{search_term}' by {search_by}!\n")
            return
        
        print(f"\n{'='*80}")
        print(f"🔍 SEARCH RESULTS ({len(results)} found)")
        print(f"{'='*80}\n")
        
        for idx, book in enumerate(results, 1):
            status_icon = "✅" if book.status == BookStatus.AVAILABLE else "🔴"
            print(f"{idx}. {status_icon} {book.title}")
            print(f"   Author: {book.author} | Genre: {book.genre} | Year: {book.year}")
            print(f"   Status: {book.status.value}")
            print(f"   ID: {book.book_id}\n")
        
        print(f"{'='*80}\n")


# ============================================================================
# SAMPLE DATA INITIALIZATION
# ============================================================================

def initialize_library() -> Library:
    """Initialize library with sample books and members"""
    library = Library("🏛️ DELHI LIBRARY")
    
    # Add sample books
    sample_books = [
        Book("B001", "Vistas of India", "Author One", "History", 2020),
        Book("B002", "The Invention of Dreams", "Author Two", "Fiction", 2019),
        Book("B003", "Rich and Poor", "Author Three", "Economics", 2018),
        Book("B004", "Indian Cultures", "Author Four", "Culture", 2021),
        Book("B005", "Macroeconomics Fundamentals", "Author Five", "Economics", 2020),
        Book("B006", "Microeconomics Guide", "Author Six", "Economics", 2019),
        Book("B007", "Python for Beginners", "Author Seven", "Technology", 2022),
        Book("B008", "Data Science Essentials", "Author Eight", "Technology", 2021),
    ]
    
    for book in sample_books:
        library.add_book(book)
    
    # Add sample members
    sample_members = [
        Member("M001", "Rajesh Kumar", "rajesh@email.com"),
        Member("M002", "Priya Singh", "priya@email.com"),
        Member("M003", "Amit Patel", "amit@email.com"),
    ]
    
    for member in sample_members:
        library.register_member(member)
    
    return library


# ============================================================================
# MAIN APPLICATION INTERFACE
# ============================================================================

def display_menu() -> None:
    """Display main menu"""
    print(f"\n{'='*80}")
    print(f"{'♦'*80}")
    print(f"{'  '*20}🏛️  WELCOME TO THE DELHI LIBRARY  🏛️")
    print(f"{'♦'*80}")
    print(f"{'='*80}\n")
    
    menu_items = [
        ("1", "📖 View All Available Books"),
        ("2", "📚 View All Books (with status)"),
        ("3", "🔍 Search Books"),
        ("4", "✅ Borrow a Book"),
        ("5", "↩️  Return a Book"),
        ("6", "🎁 Donate a Book"),
        ("7", "👤 View Member Information"),
        ("8", "📊 Library Statistics"),
        ("9", "❌ Exit Library"),
    ]
    
    for option, description in menu_items:
        print(f"  [{option}] {description}")
    
    print(f"\n{'='*80}\n")


def get_valid_input(prompt: str, input_type: type = str, allow_empty: bool = False):
    """Get and validate user input"""
    while True:
        try:
            user_input = input(prompt).strip()
            
            if not user_input and not allow_empty:
                print("❌ Input cannot be empty! Please try again.\n")
                continue
            
            if input_type == int:
                return int(user_input)
            
            return user_input
        
        except ValueError:
            print(f"❌ Invalid input! Please enter a valid {input_type.__name__}.\n")
        except KeyboardInterrupt:
            print("\n\n👋 Thank you for using Delhi Library!\n")
            exit()
        except Exception as e:
            print(f"❌ An error occurred: {e}\n")


def main():
    """Main application loop"""
    library = initialize_library()
    
    print(f"\n✅ Library initialized with {len(library.books)} books and {len(library.members)} members!\n")
    
    while True:
        display_menu()
        
        choice = get_valid_input("Enter your choice (1-9): ")
        
        try:
            if choice == "1":
                library.display_available_books()
            
            elif choice == "2":
                library.display_all_books()
            
            elif choice == "3":
                search_term = get_valid_input("Enter search term: ")
                print("\nSearch by:\n[1] Title\n[2] Author\n[3] Genre\n")
                search_choice = get_valid_input("Enter your choice (1-3): ")
                
                search_by_map = {"1": "title", "2": "author", "3": "genre"}
                search_by = search_by_map.get(search_choice, "title")
                
                library.search_books(search_term, search_by)
            
            elif choice == "4":
                member_id = get_valid_input("Enter your Member ID: ")
                book_id = get_valid_input("Enter Book ID to borrow: ")
                library.borrow_book(member_id, book_id)
            
            elif choice == "5":
                member_id = get_valid_input("Enter your Member ID: ")
                book_id = get_valid_input("Enter Book ID to return: ")
                library.return_book(member_id, book_id)
            
            elif choice == "6":
                title = get_valid_input("Enter book title: ")
                author = get_valid_input("Enter author name: ")
                genre = get_valid_input("Enter genre: ")
                year = get_valid_input("Enter publication year: ", input_type=int)
                library.donate_book(title, author, genre, year)
            
            elif choice == "7":
                member_id = get_valid_input("Enter Member ID: ")
                library.display_member_info(member_id)
            
            elif choice == "8":
                library.generate_library_stats()
            
            elif choice == "9":
                print(f"\n{'='*80}")
                print(f"👋 THANK YOU FOR USING DELHI LIBRARY!")
                print(f"📖 Keep reading, keep learning!")
                print(f"{'='*80}\n")
                break
            
            else:
                print("❌ Invalid choice! Please select between 1-9.\n")
        
        except KeyboardInterrupt:
            print(f"\n\n👋 Thank you for using Delhi Library!\n")
            break
        except Exception as e:
            print(f"❌ An unexpected error occurred: {e}\n")


if __name__ == "__main__":
    main()
