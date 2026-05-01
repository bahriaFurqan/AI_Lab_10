from grocery_member_billing_system import main

raise SystemExit(main())

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime


class GroceryBillingApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Smart Grocery Billing System")
        self.root.geometry("980x680")
        self.root.minsize(940, 640)
        self.root.configure(bg="#f4efe7")

        self.store_name = "AI Lab Mini Grocery"
        self.tax_rate = 0.05
        self.menu_prices = {
            "Rice": 120.0,
            "Milk": 60.0,
            "Eggs": 18.0,
            "Bread": 45.0,
            "Sugar": 90.0,
            "Cooking Oil": 250.0,
            "Flour": 110.0,
            "Soap": 35.0,
        }

        self.customer_name_var = tk.StringVar()
        self.contact_var = tk.StringVar()
        self.item_var = tk.StringVar(value="Select Item")
        self.price_var = tk.StringVar()
        self.quantity_var = tk.StringVar(value="1")
        self.discount_var = tk.StringVar(value="0")
        self.status_var = tk.StringVar(value="Ready")
        self.clock_var = tk.StringVar()

        self._build_ui()
        self._tick_clock()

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
            text="Grocery Billing and Smart Receipt Generator",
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
            text="Enter customer details, choose a grocery item, and generate a receipt.",
            font=("Segoe UI", 10),
            bg="#f4efe7",
            fg="#5a4a3d",
        ).pack(side="right")

        main_frame = tk.Frame(self.root, bg="#f4efe7", padx=18, pady=8)
        main_frame.pack(fill="both", expand=True)

        form_frame = tk.LabelFrame(
            main_frame,
            text="Billing Details",
            font=("Segoe UI", 11, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
            padx=14,
            pady=14,
        )
        form_frame.pack(side="left", fill="both", expand=False, padx=(0, 12))

        receipt_frame = tk.LabelFrame(
            main_frame,
            text="Receipt",
            font=("Segoe UI", 11, "bold"),
            bg="#fffaf3",
            fg="#5c3d22",
            padx=12,
            pady=12,
        )
        receipt_frame.pack(side="right", fill="both", expand=True)

        self._build_form(form_frame)
        self._build_receipt_area(receipt_frame)
        self._build_footer()

    def _build_form(self, parent: tk.Widget) -> None:
        parent.columnconfigure(1, weight=1)

        labels = [
            ("Customer Name", self.customer_name_var),
            ("Contact Number", self.contact_var),
            ("Grocery Item", self.item_var),
            ("Item Price", self.price_var),
            ("Quantity", self.quantity_var),
            ("Discount %", self.discount_var),
        ]

        for row_index, (label_text, variable) in enumerate(labels):
            label = tk.Label(
                parent,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg="#fffaf3",
                fg="#5c3d22",
                anchor="w",
            )
            label.grid(row=row_index, column=0, sticky="w", padx=(4, 12), pady=8)

            if label_text == "Grocery Item":
                widget = ttk.Combobox(
                    parent,
                    textvariable=variable,
                    values=list(self.menu_prices.keys()),
                    state="readonly",
                    width=24,
                )
                widget.grid(row=row_index, column=1, sticky="ew", pady=8)
                widget.bind("<<ComboboxSelected>>", self._sync_price_from_item)
            else:
                widget = tk.Entry(parent, textvariable=variable, font=("Segoe UI", 10), width=28)
                widget.grid(row=row_index, column=1, sticky="ew", pady=8)
                if label_text == "Item Price":
                    widget.bind("<FocusOut>", self._normalize_price)

        hint_text = (
            "Smart rules: 5% auto discount for bulk orders above 5 items or Rs. 500 total, "
            "10% above 10 items or Rs. 1000 total."
        )
        tk.Label(
            parent,
            text=hint_text,
            wraplength=300,
            justify="left",
            font=("Segoe UI", 9),
            bg="#fffaf3",
            fg="#8a5b2d",
        ).grid(row=6, column=0, columnspan=2, sticky="w", padx=4, pady=(10, 6))

        button_row = tk.Frame(parent, bg="#fffaf3")
        button_row.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(14, 4))

        buttons = [
            ("Generate Receipt", self.generate_receipt, "#2d6a4f"),
            ("Save Receipt", self.save_receipt, "#415a77"),
            ("Clear", self.clear_fields, "#9c6644"),
            ("Exit", self.exit_app, "#b02e2e"),
        ]

        for index, (text, command, color) in enumerate(buttons):
            tk.Button(
                button_row,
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
            ).grid(row=0, column=index, padx=5, sticky="ew")

        for column_index in range(len(buttons)):
            button_row.columnconfigure(column_index, weight=1)

    def _build_receipt_area(self, parent: tk.Widget) -> None:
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

    def _build_footer(self) -> None:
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
            text="Tkinter Widgets Lab: Label, Entry, Button, Frame and Text",
            font=("Segoe UI", 9),
            bg="#efe4d7",
            fg="#7a5b47",
        ).pack(side="right")

    def _tick_clock(self) -> None:
        self.clock_var.set(datetime.now().strftime("%A, %d %B %Y | %I:%M:%S %p"))
        self.root.after(1000, self._tick_clock)

    def _sync_price_from_item(self, _event: object | None = None) -> None:
        selected_item = self.item_var.get()
        self.price_var.set(str(self.menu_prices.get(selected_item, "")))
        self.status_var.set(f"Selected {selected_item}.")

    def _normalize_price(self, _event: object | None = None) -> None:
        raw_price = self.price_var.get().strip()
        if not raw_price:
            return

        try:
            price_value = float(raw_price)
        except ValueError:
            self.price_var.set("")
            return

        if price_value.is_integer():
            self.price_var.set(str(int(price_value)))
        else:
            self.price_var.set(f"{price_value:.2f}")

    def _validate_inputs(self) -> tuple[bool, dict[str, object] | None]:
        name = self.customer_name_var.get().strip()
        contact = self.contact_var.get().strip()
        item = self.item_var.get().strip()
        price_text = self.price_var.get().strip()
        quantity_text = self.quantity_var.get().strip()
        discount_text = self.discount_var.get().strip() or "0"

        if not name:
            messagebox.showerror("Validation Error", "Customer name cannot be empty.")
            return False, None

        if not contact.isdigit() or len(contact) < 10 or len(contact) > 15:
            messagebox.showerror(
                "Validation Error",
                "Contact number must contain 10 to 15 digits only.",
            )
            return False, None

        if item not in self.menu_prices:
            messagebox.showerror("Validation Error", "Please select a valid grocery item.")
            return False, None

        try:
            price = float(price_text)
            quantity = int(quantity_text)
            manual_discount = float(discount_text)
        except ValueError:
            messagebox.showerror(
                "Validation Error",
                "Item price and discount must be numeric, and quantity must be a whole number.",
            )
            return False, None

        if price <= 0:
            messagebox.showerror("Validation Error", "Item price must be greater than zero.")
            return False, None

        if quantity <= 0:
            messagebox.showerror("Validation Error", "Quantity must be greater than zero.")
            return False, None

        if manual_discount < 0:
            messagebox.showerror("Validation Error", "Discount percentage cannot be negative.")
            return False, None

        return True, {
            "name": name,
            "contact": contact,
            "item": item,
            "price": price,
            "quantity": quantity,
            "manual_discount": manual_discount,
        }

    def _smart_discount_rate(self, subtotal: float, quantity: int) -> tuple[float, str]:
        if subtotal >= 100 or quantity >= 10:
            return 10.0, "Smart rule: premium order discount applied."
        if subtotal >= 50 or quantity >= 5:
            return 5.0, "Smart rule: standard bulk discount applied."
        return 0.0, "Smart rule: no automatic discount applied."

    def _suggest_related_item(self, item: str) -> str:
        suggestions = {
            "Rice": "Cooking Oil",
            "Milk": "Bread",
            "Eggs": "Bread",
            "Bread": "Butter",
            "Sugar": "Tea",
            "Cooking Oil": "Rice",
            "Flour": "Sugar",
            "Soap": "Detergent",
        }
        return suggestions.get(item, "Milk")

    def _write_placeholder_receipt(self) -> None:
        self.receipt_text.delete("1.0", tk.END)
        self.receipt_text.insert(
            tk.END,
            "Receipt preview will appear here after you click Generate Receipt.\n\n"
            "Use the form on the left to enter customer details and billing data.",
        )

    def _build_receipt_text(self, data: dict[str, object]) -> str:
        subtotal = float(data["price"]) * int(data["quantity"])
        smart_discount_rate, smart_note = self._smart_discount_rate(subtotal, int(data["quantity"]))
        manual_discount_rate = float(data["manual_discount"])
        applied_discount_rate = max(manual_discount_rate, smart_discount_rate)
        discount_amount = subtotal * (applied_discount_rate / 100)
        taxable_amount = subtotal - discount_amount
        tax_amount = taxable_amount * self.tax_rate
        final_amount = taxable_amount + tax_amount
        suggested_item = self._suggest_related_item(str(data["item"]))

        receipt_lines = [
            "=" * 56,
            f"{self.store_name:^56}",
            "=" * 56,
            f"Date/Time : {self.clock_var.get()}",
            f"Customer  : {data['name']}",
            f"Contact   : {data['contact']}",
            "-" * 56,
            f"Item      : {data['item']}",
            f"Unit Price: Rs. {float(data['price']):.2f}",
            f"Quantity  : {int(data['quantity'])}",
            f"Subtotal  : Rs. {subtotal:.2f}",
            f"Manual Discount   : {manual_discount_rate:.2f}%",
            f"Auto Discount     : {smart_discount_rate:.2f}%",
            f"Applied Discount  : {applied_discount_rate:.2f}%",
            f"Discount Amount   : Rs. {discount_amount:.2f}",
            f"Tax ({self.tax_rate * 100:.0f}%)        : Rs. {tax_amount:.2f}",
            f"Final Amount      : Rs. {final_amount:.2f}",
            "-" * 56,
            f"Suggested Add-on  : {suggested_item}",
            smart_note,
            "Thank you for shopping at AI Lab Mini Grocery.",
            "Please come again!",
            "=" * 56,
        ]
        return "\n".join(receipt_lines)

    def generate_receipt(self) -> None:
        valid, data = self._validate_inputs()
        if not valid or data is None:
            self.status_var.set("Validation failed.")
            return

        receipt_text = self._build_receipt_text(data)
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

    def clear_fields(self) -> None:
        self.customer_name_var.set("")
        self.contact_var.set("")
        self.item_var.set("Select Item")
        self.price_var.set("")
        self.quantity_var.set("1")
        self.discount_var.set("0")
        self.status_var.set("Form cleared.")
        self._write_placeholder_receipt()

    def exit_app(self) -> None:
        if messagebox.askyesno("Exit", "Do you want to exit the billing system?"):
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    GroceryBillingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
    from grocery_member_billing_system import main

    if __name__ == "__main__":
        main()