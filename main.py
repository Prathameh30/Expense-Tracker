import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import sqlite3
from datetime import datetime
import os


class ExpenseTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Personal Expense Tracker")
        self.root.geometry("900x700")
        self.root.configure(bg="#f0f0f0")

        # Initialize database
        self.init_database()

        # Create GUI
        self.create_gui()

        # Load initial data
        self.load_expenses()
        self.update_summary()

    def init_database(self):
        """Initialize SQLite database and create table if not exists"""
        self.conn = sqlite3.connect('expense_tracker.db')
        self.cursor = self.conn.cursor()

        # Create expenses table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                payment_method TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def create_gui(self):
        """Create the main GUI interface"""
        # Title
        title_label = tk.Label(
            self.root,
            text="Personal Expense Tracker",
            font=("Arial", 20, "bold"),
            bg="#f0f0f0",
            fg="#2c3e50"
        )
        title_label.pack(pady=10)

        # Main frame
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Left frame for input
        left_frame = tk.Frame(main_frame, bg="#ffffff", relief=tk.RAISED, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10), pady=5)

        # Right frame for display
        right_frame = tk.Frame(main_frame, bg="#ffffff", relief=tk.RAISED, bd=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=5)

        # Create input section
        self.create_input_section(left_frame)

        # Create display section
        self.create_display_section(right_frame)

        # Create summary section
        self.create_summary_section()

    def create_input_section(self, parent):
        """Create the expense input form"""
        tk.Label(parent, text="Add New Expense", font=("Arial", 16, "bold"),
                 bg="#ffffff", fg="#2c3e50").pack(pady=10)

        # Date selection
        tk.Label(parent, text="Date:", font=("Arial", 12),
                 bg="#ffffff").pack(anchor=tk.W, padx=20, pady=(10, 0))
        self.date_entry = DateEntry(parent, width=12, background='darkblue',
                                    foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.date_entry.pack(padx=20, pady=5, fill=tk.X)

        # Category selection
        tk.Label(parent, text="Category:", font=("Arial", 12),
                 bg="#ffffff").pack(anchor=tk.W, padx=20, pady=(10, 0))
        self.category_var = tk.StringVar()
        categories = ["Food", "Transport", "Entertainment", "Shopping",
                      "Bills", "Healthcare", "Education", "Other"]
        self.category_combo = ttk.Combobox(parent, textvariable=self.category_var,
                                           values=categories, state="readonly")
        self.category_combo.pack(padx=20, pady=5, fill=tk.X)
        self.category_combo.set("Food")

        # Description
        tk.Label(parent, text="Description:", font=("Arial", 12),
                 bg="#ffffff").pack(anchor=tk.W, padx=20, pady=(10, 0))
        self.description_entry = tk.Entry(parent, font=("Arial", 12))
        self.description_entry.pack(padx=20, pady=5, fill=tk.X)

        # Amount
        tk.Label(parent, text="Amount (₹):", font=("Arial", 12),
                 bg="#ffffff").pack(anchor=tk.W, padx=20, pady=(10, 0))
        self.amount_entry = tk.Entry(parent, font=("Arial", 12))
        self.amount_entry.pack(padx=20, pady=5, fill=tk.X)

        # Payment method
        tk.Label(parent, text="Payment Method:", font=("Arial", 12),
                 bg="#ffffff").pack(anchor=tk.W, padx=20, pady=(10, 0))
        self.payment_var = tk.StringVar()
        payment_methods = ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking"]
        self.payment_combo = ttk.Combobox(parent, textvariable=self.payment_var,
                                          values=payment_methods, state="readonly")
        self.payment_combo.pack(padx=20, pady=5, fill=tk.X)
        self.payment_combo.set("Cash")

        # Buttons frame
        button_frame = tk.Frame(parent, bg="#ffffff")
        button_frame.pack(pady=20)

        # Add expense button
        add_btn = tk.Button(button_frame, text="Add Expense",
                            command=self.add_expense, bg="#27ae60", fg="white",
                            font=("Arial", 12, "bold"), width=12)
        add_btn.pack(side=tk.LEFT, padx=5)

        # Clear button
        clear_btn = tk.Button(button_frame, text="Clear",
                              command=self.clear_fields, bg="#e74c3c", fg="white",
                              font=("Arial", 12, "bold"), width=12)
        clear_btn.pack(side=tk.LEFT, padx=5)

        # Update button
        update_btn = tk.Button(button_frame, text="Update",
                               command=self.update_expense, bg="#f39c12", fg="white",
                               font=("Arial", 12, "bold"), width=12)
        update_btn.pack(side=tk.LEFT, padx=5)

        # Delete button
        delete_btn = tk.Button(button_frame, text="Delete",
                               command=self.delete_expense, bg="#e67e22", fg="white",
                               font=("Arial", 12, "bold"), width=12)
        delete_btn.pack(side=tk.LEFT, padx=5)

    def create_display_section(self, parent):
        """Create the expense display section"""
        tk.Label(parent, text="Expense Records", font=("Arial", 16, "bold"),
                 bg="#ffffff", fg="#2c3e50").pack(pady=10)

        # Search frame
        search_frame = tk.Frame(parent, bg="#ffffff")
        search_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(search_frame, text="Search:", font=("Arial", 12),
                 bg="#ffffff").pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 12))
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.search_entry.bind('<KeyRelease>', self.search_expenses)

        # Treeview for displaying expenses
        tree_frame = tk.Frame(parent, bg="#ffffff")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("ID", "Date", "Category", "Description", "Amount", "Payment")
        self.expense_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)

        # Define column headings and widths
        self.expense_tree.heading("ID", text="ID")
        self.expense_tree.heading("Date", text="Date")
        self.expense_tree.heading("Category", text="Category")
        self.expense_tree.heading("Description", text="Description")
        self.expense_tree.heading("Amount", text="Amount (₹)")
        self.expense_tree.heading("Payment", text="Payment")

        self.expense_tree.column("ID", width=50)
        self.expense_tree.column("Date", width=100)
        self.expense_tree.column("Category", width=100)
        self.expense_tree.column("Description", width=150)
        self.expense_tree.column("Amount", width=100)
        self.expense_tree.column("Payment", width=100)

        # Scrollbar for treeview
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.expense_tree.yview)
        self.expense_tree.configure(yscrollcommand=scrollbar.set)

        self.expense_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind double-click event
        self.expense_tree.bind("<Double-1>", self.on_item_select)

    def create_summary_section(self):
        """Create summary section at the bottom"""
        summary_frame = tk.Frame(self.root, bg="#34495e", relief=tk.RAISED, bd=2)
        summary_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        tk.Label(summary_frame, text="Expense Summary", font=("Arial", 14, "bold"),
                 bg="#34495e", fg="white").pack(pady=5)

        info_frame = tk.Frame(summary_frame, bg="#34495e")
        info_frame.pack(pady=5)

        # Summary labels
        self.total_label = tk.Label(info_frame, text="Total Expenses: ₹0.00",
                                    font=("Arial", 12, "bold"), bg="#34495e", fg="#e74c3c")
        self.total_label.pack(side=tk.LEFT, padx=20)

        self.count_label = tk.Label(info_frame, text="Total Records: 0",
                                    font=("Arial", 12, "bold"), bg="#34495e", fg="#3498db")
        self.count_label.pack(side=tk.LEFT, padx=20)

        self.avg_label = tk.Label(info_frame, text="Average: ₹0.00",
                                  font=("Arial", 12, "bold"), bg="#34495e", fg="#27ae60")
        self.avg_label.pack(side=tk.LEFT, padx=20)

    def add_expense(self):
        """Add a new expense to the database"""
        try:
            date = self.date_entry.get()
            category = self.category_var.get()
            description = self.description_entry.get().strip()
            amount = float(self.amount_entry.get())
            payment_method = self.payment_var.get()

            if not description:
                messagebox.showerror("Error", "Please enter a description")
                return

            if amount <= 0:
                messagebox.showerror("Error", "Please enter a valid amount")
                return

            # Insert into database
            self.cursor.execute('''
                INSERT INTO expenses (date, category, description, amount, payment_method)
                VALUES (?, ?, ?, ?, ?)
            ''', (date, category, description, amount, payment_method))

            self.conn.commit()
            messagebox.showinfo("Success", "Expense added successfully!")

            self.clear_fields()
            self.load_expenses()
            self.update_summary()

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def load_expenses(self, search_term=""):
        """Load expenses from database into treeview"""
        # Clear existing data
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)

        # Fetch data from database
        if search_term:
            query = '''
                SELECT * FROM expenses 
                WHERE description LIKE ? OR category LIKE ?
                ORDER BY date DESC
            '''
            self.cursor.execute(query, (f"%{search_term}%", f"%{search_term}%"))
        else:
            self.cursor.execute('SELECT * FROM expenses ORDER BY date DESC')

        expenses = self.cursor.fetchall()

        # Insert data into treeview
        for expense in expenses:
            self.expense_tree.insert("", tk.END, values=expense)

    def search_expenses(self, event):
        """Search expenses based on description or category"""
        search_term = self.search_entry.get()
        self.load_expenses(search_term)

    def on_item_select(self, event):
        """Handle item selection in treeview"""
        selection = self.expense_tree.selection()
        if selection:
            item = self.expense_tree.item(selection[0])
            values = item['values']

            # Populate form fields with selected expense data
            self.date_entry.set_date(datetime.strptime(values[1], '%Y-%m-%d').date())
            self.category_var.set(values[2])
            self.description_entry.delete(0, tk.END)
            self.description_entry.insert(0, values[3])
            self.amount_entry.delete(0, tk.END)
            self.amount_entry.insert(0, str(values[4]))
            self.payment_var.set(values[5])

            # Store selected ID for updates/deletes
            self.selected_id = values[0]

    def update_expense(self):
        """Update selected expense"""
        if not hasattr(self, 'selected_id'):
            messagebox.showerror("Error", "Please select an expense to update")
            return

        try:
            date = self.date_entry.get()
            category = self.category_var.get()
            description = self.description_entry.get().strip()
            amount = float(self.amount_entry.get())
            payment_method = self.payment_var.get()

            if not description:
                messagebox.showerror("Error", "Please enter a description")
                return

            if amount <= 0:
                messagebox.showerror("Error", "Please enter a valid amount")
                return

            # Update in database
            self.cursor.execute('''
                UPDATE expenses 
                SET date=?, category=?, description=?, amount=?, payment_method=?
                WHERE id=?
            ''', (date, category, description, amount, payment_method, self.selected_id))

            self.conn.commit()
            messagebox.showinfo("Success", "Expense updated successfully!")

            self.clear_fields()
            self.load_expenses()
            self.update_summary()

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def delete_expense(self):
        """Delete selected expense"""
        if not hasattr(self, 'selected_id'):
            messagebox.showerror("Error", "Please select an expense to delete")
            return

        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this expense?")
        if result:
            try:
                self.cursor.execute('DELETE FROM expenses WHERE id=?', (self.selected_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Expense deleted successfully!")

                self.clear_fields()
                self.load_expenses()
                self.update_summary()

            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def clear_fields(self):
        """Clear all input fields"""
        self.date_entry.set_date(datetime.now().date())
        self.category_var.set("Food")
        self.description_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.payment_var.set("Cash")
        self.search_entry.delete(0, tk.END)

        # Clear selected ID
        if hasattr(self, 'selected_id'):
            delattr(self, 'selected_id')

    def update_summary(self):
        """Update summary information"""
        # Get total expenses
        self.cursor.execute('SELECT SUM(amount), COUNT(*), AVG(amount) FROM expenses')
        result = self.cursor.fetchone()

        total = result[0] if result[0] else 0
        count = result[1] if result[1] else 0
        average = result[2] if result[2] else 0

        # Update labels
        self.total_label.config(text=f"Total Expenses: ₹{total:.2f}")
        self.count_label.config(text=f"Total Records: {count}")
        self.avg_label.config(text=f"Average: ₹{average:.2f}")

    def run(self):
        """Start the application"""
        self.root.mainloop()

    def __del__(self):
        """Close database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()


# Run the application
if __name__ == "__main__":
    app = ExpenseTracker()
    app.run()
