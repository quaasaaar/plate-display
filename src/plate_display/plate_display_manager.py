from rich.console import Console, Group
from rich.table import Table
from rich.live import Live
from rich.text import Text
from rich.panel import Panel
from rich.columns import Columns


from collections import deque


class PlateLiveDisplay:
    def __init__(
        self,
        plate_name,
        rows="ABCDEFGHIJKLMNOP",
        cols=range(1, 25),
        refresh_per_second=10,
        max_properties_display=10,
    ):
        self.console = Console()
        self.rows = rows
        self.cols = cols
        self.plate_name = plate_name
        self.refresh_per_second = refresh_per_second
        self.max_properties_display = max_properties_display

        self.plate_status = {f"{r}{c}": "." for r in self.rows for c in self.cols}
        self.well_properties = {}
        self.fov_indices = {}
        self.updated_wells = deque(
            maxlen=self.max_properties_display
        )  # Track the last `max_properties_display` updated wells

    def __enter__(self):
        self.live = Live(
            console=self.console, refresh_per_second=self.refresh_per_second
        )
        self.live.__enter__()
        self._refresh()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.live.__exit__(exc_type, exc_val, exc_tb)

    def mark_well(self, well, status="X"):
        self.plate_status[well] = status
        self._refresh()

    def mark_fov(self, well: str, fov_index: int):
        """Mark a well with its current field of view (e.g., F3)."""
        self.plate_status[well] = f"F{fov_index}"
        self.fov_indices[well] = fov_index
        self._refresh()

    def update_well_properties(self, well, properties: dict):
        self.well_properties[well] = properties
        # Rotate the updated wells list, add the current well at the front
        if well not in self.updated_wells:
            self.updated_wells.appendleft(well)
        self._refresh()

    def _generate_plate_table(self):
        table = Table(
            show_header=True,
            header_style="bold magenta",
            box=None,
            title="Plate Layout",
        )
        table.add_column("Row", justify="center", no_wrap=True)
        for col in self.cols:
            table.add_column(str(col), justify="center", no_wrap=True)

        for row in self.rows:
            row_cells = [row]
            for col in self.cols:
                well = f"{row}{col}"
                status = self.plate_status.get(well, ".")
                cell = Text(str(status))

                # Color logic
                if isinstance(status, str) and status.startswith("F"):
                    cell.stylize("bold yellow")
                elif status == "X":
                    cell.stylize("bold green")
                elif status == ".":
                    cell.stylize("dim")
                elif status == "!":
                    cell.stylize("bold red")

                row_cells.append(cell)
            table.add_row(*row_cells)

        return table

    def _generate_properties_panel(self, max_items=10):
        all_props = set()
        for props in self.well_properties.values():
            all_props.update(props.keys())
        prop_keys = sorted(all_props)

        table = Table(
            title="Well Properties", show_header=True, header_style="bold cyan"
        )
        table.add_column("Well", style="bold", no_wrap=True)
        for prop in prop_keys:
            table.add_column(prop.title(), justify="center", no_wrap=True)

        # Show the last updated `max_items` wells
        count = 0
        for well in self.updated_wells:
            prop_dict = self.well_properties.get(well, {})
            row = [well]
            for prop in prop_keys:
                val = prop_dict.get(prop, "")
                if isinstance(val, float):
                    val = f"{val:.2f}"
                row.append(str(val))
            table.add_row(*row)
            count += 1
            if count >= max_items:
                break

        return table

    def _refresh(self):
        plate_table = self._generate_plate_table()
        properties_panel = self._generate_properties_panel()

        layout = Group(
            Panel(f"[bold blue]Processing Plate: {self.plate_name}", padding=(0, 1)),
            Columns([plate_table, properties_panel], expand=True),
        )
        self.live.update(layout)


if __name__ == "__main__":
    import random
    import time

    # Simulate data processing loop
    with PlateLiveDisplay("TestPlate_FoVs", refresh_per_second=100) as display:
        wells = [f"{r}{c}" for r in "ABCDEFGHIJKLMNOP" for c in range(1, 25)]

        for well in wells:
            # well = random.choice(wells)
            for f in range(1, 25):
                display.mark_fov(well, f)

            display.mark_well(well, "✅")
            display.update_well_properties(
                well,
                {
                    "cell area": random.uniform(0.2, 0.8),
                    "cell std": random.uniform(0.05, 0.15),
                    "n_cells": random.randint(80, 300),
                },
            )
