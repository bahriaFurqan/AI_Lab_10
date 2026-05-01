import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk


class GroceryBillingApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Smart Grocery Billing System")
        self.root.geometry("1240x780")
        self.root.minsize(1160, 700)
        self.root.configure(bg="#f4efe7")

        self.store_name = "AI Lab Mini Grocery"
        self.tax_rate = 0.05
        self.member_discount_rate = 0.10
        self.member_file = os.path.join(os.path.dirname(__file__), "member_registry.json")
        self.members = self._load_members()
        self.next_member_number = self._next_member_number()

        self.item_catalog = {
            "Rice": 120.0,
            "Milk": 60.0,
            "Eggs": 18.0,
            "Bread": 45.0,
            "Sugar": 90.0,
            "Cooking Oil": 250.0,
            "Flour": 110.0,
            "Soap": 35.0,
            "Tea Powder": 75.0,
            "Lentils": 140.0,
        }

        self.customer_type_var = tk.StringVar(value="member")
        self.member_id_var = tk.StringVar()
        self.customer_name_var = tk.StringVar()
        self.contact_var = tk.StringVar()
        self.address_var = tk.StringVar()
        self.item_var = tk.StringVar(value="Select Grocery Item")
        self.price_var = tk.StringVar()
        self.quantity_var = tk.StringVar(value="1")
        self.clock_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")
        self.subtotal_var = tk.StringVar(value="Rs. 0.00")
        self.discount_var = tk.StringVar(value="Rs. 0.00 (0%)")
        self.tax_var = tk.StringVar(value="Rs. 0.00")
        self.total_var = tk.StringVar(value="Rs. 0.00")

        self.cart = []
        self.cart_line_id = 1

        self._build_ui()
        self._tick_clock()
        self._refresh_totals()

    def _build_ui(self) -> None:
        header_frame = tk.Frame(self.root, bg="#7a4f2b", padx=18, pady=14)
        header_frame.pack(fill="x")

        title_label = tk.Label(
            header_frame,
            text=self.store_name,
            font=("Segoe UI", 24, "bold"),
            bg="#7a4f2b",
            fg="#fff8f0",
        )
        title_label.pack(anchor="w")

        subtitle_label = tk.Label(
            header_frame,
            text="Member Registration, Multi-Item Billing and Smart Receipt Generator",
            font=("Segoe UI", 11),
            bg="#7a4f2b",
            fg="#f7e8d4",
        )
        subtitle_label.pack(anchor="w", pady=(4, 0))

        info_bar = tk.Frame(self.root, bg="#f4efe7", padx=18, pady=10)
        info_bar.pack(fill="x")

        tk.Label(
            info_bar,
            textvariable=self.clock_var,
            font=("Segoe UI", 10, "bold"),
            bg="#f4efe7",
            fg="#6a4023",
        ).pack(side="left")

        tk.Label(
            info_bar,
            text="Register members, add multiple grocery items to the cart, then generate a receipt.",
            font=("Segoe UI", 10),
            bg="#f4efe7",
            fg="#5a4a3d",
        ).pack(side="right")

        main_frame = tk.Frame(self.root, bg="#f4efe7", padx=18, pady=8)
        main_frame.pack(fill="both", expand=True)
        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(0, weight=1)

        customer_frame = tk.LabelFrame(
            main_frame,
            text="Customer Membership",
            font=("Segoe UI", 11, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
            padx=14,
            pady=14,
        )
        customer_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        billing_frame = tk.LabelFrame(
            main_frame,
            text="Cart and Billing",
            font=("Segoe UI", 11, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
            padx=12,
            pady=12,
        )
        billing_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 12))

        receipt_frame = tk.LabelFrame(
            main_frame,
            text="Receipt",
            font=("Segoe UI", 11, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
            padx=12,
            pady=12,
        )
        receipt_frame.grid(row=0, column=2, sticky="nsew")

        self._build_customer_section(customer_frame)
        self._build_billing_section(billing_frame)
        self._build_receipt_section(receipt_frame)

        footer = tk.Frame(self.root, bg="#efe4d7", padx=18, pady=8)
        footer.pack(fill="x", side="bottom")

        tk.Label(
            footer,
            textvariable=self.status_var,
            font=("Segoe UI", 10, "bold"),
            bg="#efe4d7",
            fg="#5c3d22",
        ).pack(side="left")

        tk.Label(
            footer,
            text="Tkinter Widgets Lab: Label, Entry, Button, Frame, Text and Treeview",
            font=("Segoe UI", 9),
            bg="#efe4d7",
            fg="#7a5b47",
        ).pack(side="right")

    def _build_customer_section(self, parent: tk.Widget) -> None:
        parent.columnconfigure(1, weight=1)

        mode_frame = tk.Frame(parent, bg="#fffaf3")
        mode_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        tk.Label(
            mode_frame,
            text="Customer Type",
            font=("Segoe UI", 10, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
        ).pack(anchor="w")

        tk.Radiobutton(
            mode_frame,
            text="Registered Member",
            variable=self.customer_type_var,
            value="member",
            command=self._update_customer_mode,
            font=("Segoe UI", 10),
            bg="#fffaf3",
            fg="#5c3d22",
            activebackground="#fffaf3",
        ).pack(anchor="w")

        tk.Radiobutton(
            mode_frame,
            text="Walk-in Customer",
            variable=self.customer_type_var,
            value="walkin",
            command=self._update_customer_mode,
            font=("Segoe UI", 10),
            bg="#fffaf3",
            fg="#5c3d22",
            activebackground="#fffaf3",
        ).pack(anchor="w")

        tk.Label(
            parent,
            text="Member ID",
            font=("Segoe UI", 10, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
        ).grid(row=1, column=0, sticky="w", pady=6)

        tk.Entry(parent, textvariable=self.member_id_var, font=("Segoe UI", 10)).grid(
            row=1, column=1, sticky="ew", pady=6
        )

        member_actions = tk.Frame(parent, bg="#fffaf3")
        member_actions.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        member_actions.columnconfigure(0, weight=1)
        member_actions.columnconfigure(1, weight=1)

        tk.Button(
            member_actions,
            text="Load Member",
            command=self.load_member,
            font=("Segoe UI", 10, "bold"),
            bg="#415a77",
            fg="white",
            activebackground="#415a77",
            activeforeground="white",
            bd=0,
            padx=10,
            pady=7,
            cursor="hand2",
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))

        tk.Button(
            member_actions,
            text="Register Member",
            command=self.register_member,
            font=("Segoe UI", 10, "bold"),
            bg="#2d6a4f",
            fg="white",
            activebackground="#2d6a4f",
            activeforeground="white",
            bd=0,
            padx=10,
            pady=7,
            cursor="hand2",
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        fields = [
            ("Customer Name", self.customer_name_var),
            ("Contact Number", self.contact_var),
            ("Address", self.address_var),
        ]

        for row_offset, (label_text, variable) in enumerate(fields, start=3):
            tk.Label(
                parent,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg="#fffaf3",
                fg="#5c3d22",
            ).grid(row=row_offset, column=0, sticky="w", pady=6)
            tk.Entry(parent, textvariable=variable, font=("Segoe UI", 10)).grid(
                row=row_offset, column=1, sticky="ew", pady=6
            )

        tk.Label(
            parent,
            text=(
                "Registered members receive the discount automatically.\n"
                "Walk-in customers enter their details manually and do not get a membership discount."
            ),
            wraplength=270,
            justify="left",
            font=("Segoe UI", 9),
            bg="#fffaf3",
            fg="#8a5b2d",
        ).grid(row=6, column=0, columnspan=2, sticky="w", pady=(10, 8))

        self.member_status_label = tk.Label(
            parent,
            text="No member loaded.",
            wraplength=270,
            justify="left",
            font=("Segoe UI", 9, "bold"),
            bg="#fffaf3",
            fg="#6a4023",
        )
        self.member_status_label.grid(row=7, column=0, columnspan=2, sticky="w", pady=(0, 4))

    def _build_billing_section(self, parent: tk.Widget) -> None:
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(4, weight=1)

        fields = [
            ("Grocery Item", self.item_var),
            ("Item Price", self.price_var),
            ("Quantity", self.quantity_var),
        ]

        for row_index, (label_text, variable) in enumerate(fields):
            tk.Label(
                parent,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg="#fffaf3",
                fg="#5c3d22",
            ).grid(row=row_index, column=0, sticky="w", pady=6)

            if label_text == "Grocery Item":
                item_box = ttk.Combobox(
                    parent,
                    textvariable=variable,
                    values=list(self.item_catalog.keys()),
                    state="readonly",
                    width=26,
                )
                item_box.grid(row=row_index, column=1, sticky="ew", pady=6)
                item_box.bind("<<ComboboxSelected>>", self._sync_price_from_item)
            else:
                tk.Entry(parent, textvariable=variable, font=("Segoe UI", 10)).grid(
                    row=row_index, column=1, sticky="ew", pady=6
                )

        action_frame = tk.Frame(parent, bg="#fffaf3")
        action_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 10))
        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)

        tk.Button(
            action_frame,
            text="Add Item",
            command=self.add_item_to_cart,
            font=("Segoe UI", 10, "bold"),
            bg="#2d6a4f",
            fg="white",
            activebackground="#2d6a4f",
            activeforeground="white",
            bd=0,
            padx=10,
            pady=7,
            cursor="hand2",
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))

        tk.Button(
            action_frame,
            text="Remove Selected",
            command=self.remove_selected_item,
            font=("Segoe UI", 10, "bold"),
            bg="#9c6644",
            fg="white",
            activebackground="#9c6644",
            activeforeground="white",
            bd=0,
            padx=10,
            pady=7,
            cursor="hand2",
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        columns = ("item", "price", "qty", "amount")
        self.cart_tree = ttk.Treeview(parent, columns=columns, show="headings", height=13)
        self.cart_tree.grid(row=4, column=0, columnspan=2, sticky="nsew")

        self.cart_tree.heading("item", text="Item")
        self.cart_tree.heading("price", text="Price")
        self.cart_tree.heading("qty", text="Qty")
        self.cart_tree.heading("amount", text="Amount")

        self.cart_tree.column("item", width=180, anchor="w")
        self.cart_tree.column("price", width=80, anchor="e")
        self.cart_tree.column("qty", width=60, anchor="center")
        self.cart_tree.column("amount", width=90, anchor="e")

        tree_scroll = ttk.Scrollbar(parent, orient="vertical", command=self.cart_tree.yview)
        tree_scroll.grid(row=4, column=2, sticky="ns")
        self.cart_tree.configure(yscrollcommand=tree_scroll.set)

        totals_frame = tk.Frame(parent, bg="#fffaf3")
        totals_frame.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(10, 0))

        total_rows = [
            ("Subtotal", self.subtotal_var),
            ("Member Discount", self.discount_var),
            ("Tax", self.tax_var),
            ("Final Total", self.total_var),
        ]

        for index, (label_text, variable) in enumerate(total_rows):
            tk.Label(
                totals_frame,
                text=f"{label_text}:",
                font=("Segoe UI", 10, "bold"),
                bg="#fffaf3",
                fg="#5c3d22",
            ).grid(row=index, column=0, sticky="w", pady=3)
            tk.Label(
                totals_frame,
                textvariable=variable,
                font=("Segoe UI", 10, "bold"),
                bg="#fffaf3",
                fg="#1f3d2b",
            ).grid(row=index, column=1, sticky="w", pady=3)

        button_frame = tk.Frame(parent, bg="#fffaf3")
        button_frame.grid(row=6, column=0, columnspan=3, sticky="ew", pady=(12, 0))
        for idx in range(4):
            button_frame.columnconfigure(idx, weight=1)

        buttons = [
            ("Generate Receipt", self.generate_receipt, "#415a77"),
            ("Save Receipt", self.save_receipt, "#2d6a4f"),
            ("Clear All", self.clear_all, "#9c6644"),
            ("Exit", self.exit_app, "#b02e2e"),
        ]

        for column_index, (text, command, color) in enumerate(buttons):
            tk.Button(
                button_frame,
                text=text,
                command=command,
                font=("Segoe UI", 10, "bold"),
                bg=color,
                fg="white",
                activebackground=color,
                activeforeground="white",
                bd=0,
                padx=12,
                pady=8,
                cursor="hand2",
            ).grid(row=0, column=column_index, sticky="ew", padx=4)

    def _build_receipt_section(self, parent: tk.Widget) -> None:
        text_container = tk.Frame(parent, bg="#fffaf3")
        text_container.pack(fill="both", expand=True)

        self.receipt_text = tk.Text(
            text_container,
            wrap="word",
            font=("Consolas", 10),
            bg="#fffdf8",
            fg="#1f1f1f",
            relief="solid",
            bd=1,
            padx=10,
            pady=10,
        )
        self.receipt_text.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(text_container, command=self.receipt_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.receipt_text.configure(yscrollcommand=scrollbar.set)

        self._write_placeholder_receipt()

    def _load_members(self) -> list[dict]:
        if not os.path.exists(self.member_file):
            return []

        try:
            with open(self.member_file, "r", encoding="utf-8") as file_handle:
                data = json.load(file_handle)
        except (OSError, json.JSONDecodeError):
            return []

        if not isinstance(data, list):
            return []
        return data

    def _save_members(self) -> None:
        with open(self.member_file, "w", encoding="utf-8") as file_handle:
            json.dump(self.members, file_handle, indent=2)

    def _next_member_number(self) -> int:
        highest = 0
        for member in self.members:
            member_id = str(member.get("member_id", ""))
            if member_id.startswith("GM-"):
                try:
                    highest = max(highest, int(member_id.split("-", 1)[1]))
                except (IndexError, ValueError):
                    continue
        return highest + 1

    def _generate_member_id(self) -> str:
        member_id = f"GM-{self.next_member_number:04d}"
        self.next_member_number += 1
        return member_id

    def _tick_clock(self) -> None:
        self.clock_var.set(datetime.now().strftime("%A, %d %B %Y | %I:%M:%S %p"))
        self.root.after(1000, self._tick_clock)

    def _update_customer_mode(self) -> None:
        if self.customer_type_var.get() == "walkin":
            self.status_var.set("Walk-in customer mode selected.")
        else:
            self.status_var.set("Registered member mode selected.")

    def _sync_price_from_item(self, _event=None) -> None:
        item_name = self.item_var.get()
        self.price_var.set(f"{self.item_catalog.get(item_name, 0.0):.2f}")
        self.status_var.set(f"Selected item: {item_name}.")

    def _validate_contact(self, contact: str) -> bool:
        return contact.isdigit() and 10 <= len(contact) <= 15

    def _validate_customer_fields(self) -> tuple[bool, str]:
        name = self.customer_name_var.get().strip()
        contact = self.contact_var.get().strip()
        address = self.address_var.get().strip()

        if not name:
            return False, "Customer name cannot be empty."
        if not self._validate_contact(contact):
            return False, "Contact number must contain 10 to 15 digits only."
        if not address:
            return False, "Address cannot be empty."
        return True, ""

    def _get_member_record(self, member_id: str) -> dict | None:
        normalized_id = member_id.strip().upper()
        for member in self.members:
            if str(member.get("member_id", "")).upper() == normalized_id:
                return member
        return None

    def register_member(self) -> None:
        valid, message = self._validate_customer_fields()
        if not valid:
            messagebox.showerror("Validation Error", message)
            return

        customer_data = {
            "member_id": self._generate_member_id(),
            "name": self.customer_name_var.get().strip(),
            "contact": self.contact_var.get().strip(),
            "address": self.address_var.get().strip(),
            "registered_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.members.append(customer_data)
        self._save_members()
        self.member_id_var.set(customer_data["member_id"])
        self.customer_type_var.set("member")
        self.member_status_label.config(text=f"Registered member saved: {customer_data['member_id']}")
        self.status_var.set(f"Member registered with ID {customer_data['member_id']}.")
        messagebox.showinfo(
            "Member Registered",
            f"Customer registered successfully. Member ID: {customer_data['member_id']}",
        )

    def load_member(self) -> None:
        member_id = self.member_id_var.get().strip()
        if not member_id:
            messagebox.showerror("Validation Error", "Enter a member ID to load.")
            return

        member = self._get_member_record(member_id)
        if not member:
            messagebox.showerror("Not Found", "Member ID not found.")
            return

        self.customer_type_var.set("member")
        self.customer_name_var.set(str(member.get("name", "")))
        self.contact_var.set(str(member.get("contact", "")))
        self.address_var.set(str(member.get("address", "")))
        self.member_status_label.config(text=f"Loaded member: {member['member_id']}")
        self.status_var.set(f"Member {member['member_id']} loaded into the form.")

    def add_item_to_cart(self) -> None:
        item_name = self.item_var.get().strip()
        price_text = self.price_var.get().strip()
        quantity_text = self.quantity_var.get().strip()

        if item_name not in self.item_catalog:
            messagebox.showerror("Validation Error", "Please select a valid grocery item.")
            return

        try:
            price = float(price_text)
            quantity = int(quantity_text)
        except ValueError:
            messagebox.showerror(
                "Validation Error",
                "Item price must be numeric and quantity must be a whole number.",
            )
            return

        if price <= 0:
            messagebox.showerror("Validation Error", "Item price must be greater than zero.")
            return

        if quantity <= 0:
            messagebox.showerror("Validation Error", "Quantity must be greater than zero.")
            return

        amount = price * quantity
        line_id = str(self.cart_line_id)
        self.cart_line_id += 1

        cart_item = {
            "line_id": line_id,
            "item": item_name,
            "price": price,
            "quantity": quantity,
            "amount": amount,
        }
        self.cart.append(cart_item)

        self.cart_tree.insert(
            "",
            "end",
            iid=line_id,
            values=(item_name, f"{price:.2f}", quantity, f"{amount:.2f}"),
        )

        self.status_var.set(f"Added {item_name} x{quantity} to the cart.")
        self._refresh_totals()

    def remove_selected_item(self) -> None:
        selected = self.cart_tree.selection()
        if not selected:
            messagebox.showinfo("Remove Item", "Select an item in the cart to remove.")
            return

        selected_id = selected[0]
        self.cart = [item for item in self.cart if item["line_id"] != selected_id]
        self.cart_tree.delete(selected_id)
        self.status_var.set("Selected item removed from the cart.")
        self._refresh_totals()

    def clear_cart(self) -> None:
        self.cart.clear()
        for child in self.cart_tree.get_children():
            self.cart_tree.delete(child)
        self.status_var.set("Cart cleared.")
        self._refresh_totals()

    def _membership_discount_applies(self) -> tuple[float, dict | None]:
        if self.customer_type_var.get() != "member":
            return 0.0, None

        member_id = self.member_id_var.get().strip()
        member = self._get_member_record(member_id)
        if not member:
            return 0.0, None

        return self.member_discount_rate, member

    def _related_item_suggestion(self, item_name: str) -> str:
        suggestions = {
            "Rice": "Cooking Oil",
            "Milk": "Bread",
            "Eggs": "Bread",
            "Bread": "Butter",
            "Sugar": "Tea Powder",
            "Cooking Oil": "Rice",
            "Flour": "Sugar",
            "Soap": "Detergent",
            "Tea Powder": "Biscuits",
            "Lentils": "Rice",
        }
        return suggestions.get(item_name, "Milk")

    def _refresh_totals(self) -> None:
        subtotal = sum(item["amount"] for item in self.cart)
        discount_rate, _ = self._membership_discount_applies()
        discount_amount = subtotal * discount_rate
        taxable_amount = subtotal - discount_amount
        tax_amount = taxable_amount * self.tax_rate
        final_amount = taxable_amount + tax_amount

        self.subtotal_var.set(f"Rs. {subtotal:.2f}")
        self.discount_var.set(f"Rs. {discount_amount:.2f} ({discount_rate * 100:.0f}%)")
        self.tax_var.set(f"Rs. {tax_amount:.2f}")
        self.total_var.set(f"Rs. {final_amount:.2f}")

    def _write_placeholder_receipt(self) -> None:
        self.receipt_text.delete("1.0", tk.END)
        self.receipt_text.insert(
            tk.END,
            "Receipt preview will appear here after you generate the bill.\n\n"
            "Register a member or enter walk-in details, add multiple grocery items, and then click Generate Receipt.",
        )

    def _build_receipt_text(self) -> str:
        subtotal = sum(item["amount"] for item in self.cart)
        discount_rate, member = self._membership_discount_applies()
        discount_amount = subtotal * discount_rate
        taxable_amount = subtotal - discount_amount
        tax_amount = taxable_amount * self.tax_rate
        final_amount = taxable_amount + tax_amount
        receipt_no = datetime.now().strftime("GB%Y%m%d%H%M%S")
        suggestion = self._related_item_suggestion(self.cart[-1]["item"])

        lines = [
            "=" * 72,
            f"{self.store_name:^72}",
            "=" * 72,
            f"Receipt No : {receipt_no}",
            f"Date/Time  : {self.clock_var.get()}",
            "-" * 72,
        ]

        if self.customer_type_var.get() == "member":
            if not member:
                raise ValueError("Load a valid member ID before generating a member receipt.")
            lines.extend(
                [
                    "Customer Type : Registered Member",
                    f"Member ID     : {member['member_id']}",
                    f"Name          : {member['name']}",
                    f"Contact       : {member['contact']}",
                    f"Address       : {member['address']}",
                ]
            )
        else:
            ok, message = self._validate_customer_fields()
            if not ok:
                raise ValueError(message)
            lines.extend(
                [
                    "Customer Type : Walk-in Customer",
                    f"Name          : {self.customer_name_var.get().strip()}",
                    f"Contact       : {self.contact_var.get().strip()}",
                    f"Address       : {self.address_var.get().strip()}",
                ]
            )

        lines.extend(
            [
                "-" * 72,
                f"{'Item':<22}{'Price':>12}{'Qty':>8}{'Amount':>16}",
                "-" * 72,
            ]
        )

        for item in self.cart:
            lines.append(
                f"{item['item']:<22}{item['price']:>12.2f}{item['quantity']:>8}{item['amount']:>16.2f}"
            )

        lines.extend(
            [
                "-" * 72,
                f"Subtotal                 : Rs. {subtotal:.2f}",
                f"Membership Discount      : Rs. {discount_amount:.2f}",
                f"Tax ({self.tax_rate * 100:.0f}%)                 : Rs. {tax_amount:.2f}",
                f"Final Payable Amount     : Rs. {final_amount:.2f}",
                f"Suggested Add-on Item    : {suggestion}",
                "-" * 72,
                "Thank you for shopping at AI Lab Mini Grocery.",
                "Please visit again.",
                "=" * 72,
            ]
        )
        return "\n".join(lines)

    def generate_receipt(self) -> None:
        if not self.cart:
            messagebox.showerror("Validation Error", "Add at least one item to the cart first.")
            return

        if self.customer_type_var.get() == "member":
            if not self.member_id_var.get().strip():
                messagebox.showerror("Validation Error", "Enter or load a registered member ID.")
                return
            if not self._get_member_record(self.member_id_var.get().strip()):
                messagebox.showerror("Validation Error", "Member ID not found. Load a valid member first.")
                return
        else:
            valid, message = self._validate_customer_fields()
            if not valid:
                messagebox.showerror("Validation Error", message)
                return

        try:
            receipt_text = self._build_receipt_text()
        except ValueError as error:
            messagebox.showerror("Validation Error", str(error))
            return

        self.receipt_text.delete("1.0", tk.END)
        self.receipt_text.insert(tk.END, receipt_text)
        self.status_var.set("Receipt generated successfully.")

    def save_receipt(self) -> None:
        receipt_content = self.receipt_text.get("1.0", tk.END).strip()
        if not receipt_content or receipt_content.startswith("Receipt preview will appear here"):
            messagebox.showinfo("Save Receipt", "Generate a receipt before saving it.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Receipt",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not file_path:
            return

        with open(file_path, "w", encoding="utf-8") as file_handle:
            file_handle.write(receipt_content)

        self.status_var.set(f"Receipt saved to {file_path}.")
        messagebox.showinfo("Save Receipt", "Receipt saved successfully.")

    def clear_all(self) -> None:
        self.customer_type_var.set("member")
        self.member_id_var.set("")
        self.customer_name_var.set("")
        self.contact_var.set("")
        self.address_var.set("")
        self.item_var.set("Select Grocery Item")
        self.price_var.set("")
        self.quantity_var.set("1")
        self.member_status_label.config(text="No member loaded.")
        self.clear_cart()
        self._write_placeholder_receipt()
        self.status_var.set("Form cleared.")
        self._refresh_totals()

    def exit_app(self) -> None:
        if messagebox.askyesno("Exit", "Do you want to exit the billing system?"):
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    GroceryBillingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
