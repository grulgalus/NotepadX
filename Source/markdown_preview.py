import re
import tkinter as tk


_INLINE_PATTERN = re.compile(
    r"(?P<code>`[^`]+`)"
    r"|(?P<strong>\*\*[^*]+\*\*|__[^_]+__)"
    r"|(?P<strike>~~[^~]+~~)"
    r"|(?P<link>\[[^\]]+\]\([^)]+\))"
    r"|(?P<em>(?<!\*)\*[^*]+\*(?!\*)|(?<!_)_[^_]+_(?!_))"
)
_HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_LIST_PATTERN = re.compile(r"^\s*((?:[-+*])|(?:\d+[.)]))\s+(.+)$")
_LINK_PATTERN = re.compile(r"^\[([^\]]+)\]\([^)]+\)$")
_RULE_PATTERN = re.compile(r"^(?:\*\s*){3,}$|^(?:-\s*){3,}$|^(?:_\s*){3,}$")


def render_markdown(widget, source, font_family, font_size, palette):
    for header in getattr(widget, "_markdown_code_headers", ()):
        if header.winfo_exists():
            header.destroy()
    widget._markdown_code_headers = []

    if not getattr(widget, "_markdown_code_resize_bound", False):
        def resize_code_headers(event):
            for header in widget._markdown_code_headers:
                if header.winfo_exists():
                    header.configure(width=max(1, event.width - 42))

        widget.bind("<Configure>", resize_code_headers, add="+")
        widget._markdown_code_resize_bound = True

    widget.configure(state="normal")
    widget.delete("1.0", "end")
    widget.tag_configure(
        "h1",
        font=(font_family, font_size + 7, "bold"),
        foreground=palette["accent"],
        spacing1=8,
        spacing3=4,
    )
    widget.tag_configure(
        "h2",
        font=(font_family, font_size + 5, "bold"),
        foreground=palette["accent"],
        spacing1=7,
        spacing3=3,
    )
    widget.tag_configure(
        "h3",
        font=(font_family, font_size + 3, "bold"),
        spacing1=6,
        spacing3=2,
    )
    for level in range(4, 7):
        widget.tag_configure(
            f"h{level}",
            font=(font_family, font_size + 1, "bold"),
            spacing1=5,
            spacing3=2,
        )
    widget.tag_configure("bold", font=(font_family, font_size, "bold"))
    widget.tag_configure("italic", font=(font_family, font_size, "italic"))
    widget.tag_configure(
        "strike",
        font=(font_family, font_size, "overstrike"),
        foreground=palette["muted"],
    )
    widget.tag_configure(
        "inline_code",
        font=(font_family, max(8, font_size - 1)),
        foreground=palette["accent"],
        background=palette["panel"],
    )
    widget.tag_configure(
        "code_block",
        font=(font_family, max(8, font_size - 1)),
        foreground=palette["text_color"],
        background=palette["panel"],
        lmargin1=12,
        lmargin2=12,
        rmargin=12,
        spacing1=6,
        spacing3=6,
    )
    widget.tag_configure(
        "quote",
        foreground=palette["muted"],
        lmargin1=16,
        lmargin2=16,
    )
    widget.tag_configure(
        "list_marker",
        foreground=palette["accent"],
        lmargin1=8,
        lmargin2=8,
    )
    widget.tag_configure(
        "link",
        foreground=palette["accent"],
        underline=True,
    )
    widget.tag_configure(
        "rule",
        foreground=palette["border"],
        justify="center",
    )

    has_block = False
    last_block_kind = None

    def begin_block(kind):
        nonlocal has_block, last_block_kind
        if has_block:
            is_continuation = kind == last_block_kind and kind in ("list", "quote")
            separator = "\n" if is_continuation else "\n\n"
            widget.insert("end", separator)
        has_block = True
        last_block_kind = kind

    def insert_inline(text, base_tags=()):
        position = 0
        for match in _INLINE_PATTERN.finditer(text):
            if match.start() > position:
                widget.insert("end", text[position:match.start()], base_tags)
            token = match.group()
            if match.group("code"):
                widget.insert("end", token[1:-1], (*base_tags, "inline_code"))
            elif match.group("strong"):
                widget.insert("end", token[2:-2], (*base_tags, "bold"))
            elif match.group("strike"):
                widget.insert("end", token[2:-2], (*base_tags, "strike"))
            elif match.group("em"):
                widget.insert("end", token[1:-1], (*base_tags, "italic"))
            else:
                link = _LINK_PATTERN.match(token)
                if link:
                    widget.insert("end", link.group(1), (*base_tags, "link"))
                else:
                    widget.insert("end", token, base_tags)
            position = match.end()
        if position < len(text):
            widget.insert("end", text[position:], base_tags)

    def insert_paragraph(lines):
        if not lines:
            return
        begin_block("paragraph")
        insert_inline(" ".join(line.strip() for line in lines))

    def insert_code_block(code):
        begin_block("code")
        header = tk.Frame(
            widget,
            bg=palette["panel"],
            width=max(1, widget.winfo_width() - 42),
            height=30,
        )
        header.pack_propagate(False)
        copy_button = tk.Button(
            header,
            text="⧉",
            command=lambda value=code: copy_code(value),
            bg=palette["panel"],
            fg=palette["muted"],
            activebackground=palette["card"],
            activeforeground=palette["text_color"],
            relief="flat",
            bd=0,
            padx=8,
            font=("Segoe UI Symbol", 10),
            cursor="hand2",
            takefocus=False,
        )
        copy_button.pack(side="right")
        widget._markdown_code_headers.append(header)
        widget.window_create("end", window=header, padx=0, pady=0)
        widget.insert("end", "\n")
        if code:
            widget.insert("end", code, "code_block")

    def copy_code(code):
        widget.clipboard_clear()
        widget.clipboard_append(code)

    paragraph = []
    code_lines = []
    in_code = False
    for line in source.splitlines():
        if in_code:
            if line.strip().startswith("```"):
                insert_code_block("\n".join(code_lines))
                code_lines = []
                in_code = False
            else:
                code_lines.append(line)
            continue

        if line.strip().startswith("```"):
            insert_paragraph(paragraph)
            paragraph = []
            in_code = True
            continue
        if not line.strip():
            insert_paragraph(paragraph)
            paragraph = []
            last_block_kind = None
            continue

        heading = _HEADING_PATTERN.match(line)
        if heading:
            insert_paragraph(paragraph)
            paragraph = []
            level = len(heading.group(1))
            begin_block(f"h{level}")
            insert_inline(heading.group(2), (f"h{level}",))
            continue

        if _RULE_PATTERN.match(line.strip()):
            insert_paragraph(paragraph)
            paragraph = []
            begin_block("rule")
            widget.insert("end", "--------------------------------", "rule")
            continue

        list_item = _LIST_PATTERN.match(line)
        if list_item:
            insert_paragraph(paragraph)
            paragraph = []
            begin_block("list")
            widget.insert("end", f"{list_item.group(1)} ", "list_marker")
            insert_inline(list_item.group(2))
            continue

        if line.lstrip().startswith(">"):
            insert_paragraph(paragraph)
            paragraph = []
            begin_block("quote")
            insert_inline(line.lstrip()[1:].lstrip(), ("quote",))
            continue

        paragraph.append(line)

    insert_paragraph(paragraph)
    if in_code:
        insert_code_block("\n".join(code_lines))
    widget.configure(state="disabled")
