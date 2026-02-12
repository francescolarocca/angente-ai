"""
GTK3 overlay window — transparent, always-on-top floating record button.
Positioned at the bottom-right of the screen.
"""

import logging
import threading
import time

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango

from .config import get_config, MODES

logger = logging.getLogger(__name__)

# Overlay dimensions
BUTTON_SIZE = 64
WINDOW_PADDING = 16
WINDOW_MARGIN = 24  # Margin from screen edge

# Colors (RGBA)
COLOR_IDLE = (0.18, 0.18, 0.22, 0.85)       # Dark charcoal
COLOR_RECORDING = (0.85, 0.15, 0.15, 0.9)   # Red
COLOR_PROCESSING = (0.95, 0.65, 0.1, 0.9)   # Amber
COLOR_HOVER = (0.25, 0.25, 0.30, 0.9)       # Lighter charcoal
COLOR_TEXT = (1.0, 1.0, 1.0, 1.0)           # White

# Minimum recording duration to prevent accidental stop
MIN_RECORD_DURATION = 0.5

# Drag threshold - minimum pixels to move before considering it a drag
DRAG_THRESHOLD = 5


class OverlayWindow(Gtk.Window):
    """Transparent floating overlay with a record button."""

    # States
    STATE_IDLE = "idle"
    STATE_RECORDING = "recording"
    STATE_PROCESSING = "processing"

    def __init__(self, on_record_toggle):
        """
        Args:
            on_record_toggle: Callback(is_recording: bool) called when button is toggled.
                              is_recording=True means recording just started.
                              is_recording=False means recording just stopped.
        """
        super().__init__(type=Gtk.WindowType.TOPLEVEL)

        self._on_record_toggle = on_record_toggle
        self._state = self.STATE_IDLE
        self._hover = False
        self._pulse_alpha = 0.0
        self._pulse_direction = 1
        self._pulse_timer = None
        
        # Dragging and recording state
        self._dragging = False
        self._drag_offset_x = 0
        self._drag_offset_y = 0
        self._start_record_time = 0
        
        # Click vs drag detection
        self._click_start_x = 0
        self._click_start_y = 0
        self._is_potential_drag = False
        
        # Config and mode
        self._config = get_config()

        self._setup_window()
        self._setup_drawing()
        self._setup_events()
        self._position_window()

    def _setup_window(self):
        """Configure the window properties."""
        self.set_title("Angente AI")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_keep_above(True)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.set_default_size(BUTTON_SIZE + WINDOW_PADDING * 2,
                              BUTTON_SIZE + WINDOW_PADDING * 2 + 20)
        
        # Never steal focus from other windows
        self.set_accept_focus(False)

        # Enable RGBA visual for transparency
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.set_visual(visual)
        self.set_app_paintable(True)

    def _setup_drawing(self):
        """Connect drawing signals."""
        self.connect("draw", self._on_draw)
        self.connect("destroy", Gtk.main_quit)

    def _setup_events(self):
        """Set up mouse events."""
        self.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
            | Gdk.EventMask.ENTER_NOTIFY_MASK
            | Gdk.EventMask.LEAVE_NOTIFY_MASK
        )
        self.connect("button-press-event", self._on_button_press)
        self.connect("button-release-event", self._on_button_release)
        self.connect("motion-notify-event", self._on_motion)
        self.connect("enter-notify-event", self._on_enter)
        self.connect("leave-notify-event", self._on_leave)

    def _position_window(self):
        """Position the overlay at the bottom-right of the screen."""
        screen = self.get_screen()
        monitor = screen.get_primary_monitor() or 0
        if hasattr(screen, 'get_monitor_geometry'):
            geom = screen.get_monitor_geometry(monitor)
        else:
            geom = screen.get_monitor_geometry(0)

        win_w = BUTTON_SIZE + WINDOW_PADDING * 2
        win_h = BUTTON_SIZE + WINDOW_PADDING * 2 + 20

        x = geom.x + geom.width - win_w - WINDOW_MARGIN
        y = geom.y + geom.height - win_h - WINDOW_MARGIN

        self.move(x, y)

    def set_state(self, state: str):
        """Update the overlay state and trigger redraw."""
        self._state = state
        if state == self.STATE_RECORDING:
            self._start_record_time = time.time()
            self._start_pulse_animation()
        else:
            self._stop_pulse_animation()
        self.queue_draw()

    def _start_pulse_animation(self):
        """Start the pulsing animation during recording."""
        if self._pulse_timer is None:
            self._pulse_timer = GLib.timeout_add(50, self._pulse_tick)

    def _stop_pulse_animation(self):
        """Stop the pulsing animation."""
        if self._pulse_timer is not None:
            GLib.source_remove(self._pulse_timer)
            self._pulse_timer = None
        self._pulse_alpha = 0.0

    def _pulse_tick(self):
        """Update pulse animation state."""
        self._pulse_alpha += 0.05 * self._pulse_direction
        if self._pulse_alpha >= 1.0:
            self._pulse_direction = -1
        elif self._pulse_alpha <= 0.0:
            self._pulse_direction = 1
        self.queue_draw()
        return self._state == self.STATE_RECORDING  # Continue only while recording

    # ── Drawing ──────────────────────────────────────────────────────────

    def _on_draw(self, widget, cr: cairo.Context):
        """Draw the overlay (transparent background + button)."""
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)  # Fully transparent background
        cr.paint()

        cr.set_operator(cairo.OPERATOR_OVER)

        alloc = self.get_allocation()
        cx = alloc.width / 2
        cy = WINDOW_PADDING + BUTTON_SIZE / 2
        radius = BUTTON_SIZE / 2

        # Draw button shadow
        cr.set_source_rgba(0, 0, 0, 0.3)
        cr.arc(cx + 2, cy + 2, radius, 0, 2 * 3.14159)
        cr.fill()

        # Draw button background
        if self._state == self.STATE_RECORDING:
            r, g, b, a = COLOR_RECORDING
            # Pulse glow
            glow_alpha = 0.15 + 0.15 * self._pulse_alpha
            cr.set_source_rgba(0.85, 0.15, 0.15, glow_alpha)
            cr.arc(cx, cy, radius + 8, 0, 2 * 3.14159)
            cr.fill()
        elif self._state == self.STATE_PROCESSING:
            r, g, b, a = COLOR_PROCESSING
        elif self._hover:
            r, g, b, a = COLOR_HOVER
        else:
            r, g, b, a = COLOR_IDLE

        cr.set_source_rgba(r, g, b, a)
        cr.arc(cx, cy, radius, 0, 2 * 3.14159)
        cr.fill()

        # Draw button border
        cr.set_source_rgba(1, 1, 1, 0.2)
        cr.set_line_width(1.5)
        cr.arc(cx, cy, radius, 0, 2 * 3.14159)
        cr.stroke()

        # Draw icon
        self._draw_icon(cr, cx, cy, radius)

        # Draw status text below button
        self._draw_status_text(cr, cx, alloc)

        return False

    def _draw_icon(self, cr: cairo.Context, cx: float, cy: float, radius: float):
        """Draw the microphone icon or stop square."""
        cr.set_source_rgba(*COLOR_TEXT)

        if self._state == self.STATE_RECORDING:
            # Draw stop square
            sq = radius * 0.35
            cr.rectangle(cx - sq, cy - sq, sq * 2, sq * 2)
            cr.fill()
        elif self._state == self.STATE_PROCESSING:
            # Draw three dots (processing indicator)
            dot_r = 3
            for i, dx in enumerate([-10, 0, 10]):
                alpha = 0.4 + 0.6 * ((self._pulse_alpha + i * 0.33) % 1.0)
                cr.set_source_rgba(1, 1, 1, alpha)
                cr.arc(cx + dx, cy, dot_r, 0, 2 * 3.14159)
                cr.fill()
        else:
            # Draw microphone icon (simple shape)
            # Mic body
            cr.set_line_width(2.5)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)

            # Mic head (rounded rect)
            mic_w = 8
            mic_h = 16
            mic_r = 4
            x1 = cx - mic_w / 2
            y1 = cy - mic_h / 2 - 2

            cr.new_path()
            cr.arc(cx, y1 + mic_r, mic_r, 3.14159, 0)  # Top rounded
            cr.line_to(cx + mic_w / 2, y1 + mic_h - mic_r)
            cr.arc(cx, y1 + mic_h - mic_r, mic_r, 0, 3.14159)  # Bottom rounded
            cr.close_path()
            cr.fill()

            # Mic stand (arc underneath)
            stand_r = 11
            cr.set_source_rgba(1, 1, 1, 0.9)
            cr.arc(cx, cy - 2, stand_r, 0.2 * 3.14159, 0.8 * 3.14159)
            cr.stroke()

            # Mic base line
            cr.move_to(cx, cy + stand_r - 4)
            cr.line_to(cx, cy + stand_r + 2)
            cr.stroke()
            cr.move_to(cx - 6, cy + stand_r + 2)
            cr.line_to(cx + 6, cy + stand_r + 2)
            cr.stroke()

    def _draw_status_text(self, cr: cairo.Context, cx: float, alloc):
        """Draw status text below the button."""
        text_map = {
            self.STATE_IDLE: "",
            self.STATE_RECORDING: "REC",
            self.STATE_PROCESSING: "...",
        }
        text = text_map.get(self._state, "")
        if not text:
            return

        cr.set_source_rgba(*COLOR_TEXT)
        cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(11)
        extents = cr.text_extents(text)
        tx = cx - extents.width / 2
        ty = WINDOW_PADDING + BUTTON_SIZE + 16
        cr.move_to(tx, ty)
        cr.show_text(text)
        
        # Draw mode indicator
        mode_text = self._config.current_mode[0].upper()  # First letter (S, E, C, P, R)
        cr.set_font_size(9)
        cr.set_source_rgba(0.7, 0.7, 0.7, 0.8)
        extents = cr.text_extents(mode_text)
        mode_x = WINDOW_PADDING + BUTTON_SIZE - extents.width - 4
        mode_y = WINDOW_PADDING + 12
        cr.move_to(mode_x, mode_y)
        cr.show_text(mode_text)

    # ── Events ───────────────────────────────────────────────────────────

    def _on_button_press(self, widget, event):
        """Handle mouse button press."""
        if event.button == 1:  # Left click - recording or dragging
            # Don't allow interaction while processing
            if self._state == self.STATE_PROCESSING:
                return True
            
            # Record click start position for drag detection
            self._click_start_x = event.x
            self._click_start_y = event.y
            self._is_potential_drag = True
            self._dragging = False
            
            return True
            
        elif event.button == 3:  # Right click - mode menu
            self._show_mode_menu(event)
            return True
            
        return False

    def _on_button_release(self, widget, event):
        """Handle mouse button release."""
        if event.button == 1:  # Left click release
            # If we didn't drag, treat it as a click for recording
            if self._is_potential_drag and not self._dragging:
                # This was a click, not a drag - toggle recording
                if self._state == self.STATE_IDLE:
                    self.set_state(self.STATE_RECORDING)
                    self._on_record_toggle(True)
                elif self._state == self.STATE_RECORDING:
                    # Check for minimum duration
                    if time.time() - self._start_record_time < MIN_RECORD_DURATION:
                        logger.warning("Ignoring stop click: recording is too short (< 0.5s)")
                    else:
                        self.set_state(self.STATE_PROCESSING)
                        self._on_record_toggle(False)
            
            # Reset drag state
            self._dragging = False
            self._is_potential_drag = False
            return True
        return False

    def _on_motion(self, widget, event):
        """Handle mouse motion for dragging."""
        if self._is_potential_drag:
            # Calculate distance moved from click start position
            dx = event.x - self._click_start_x
            dy = event.y - self._click_start_y
            distance = (dx**2 + dy**2)**0.5
            
            # If moved beyond threshold, start dragging
            if distance > DRAG_THRESHOLD:
                self._dragging = True
                self._is_potential_drag = False
                self._drag_offset_x = self._click_start_x
                self._drag_offset_y = self._click_start_y
        
        if self._dragging:
            # Move the window to follow the mouse
            self.move(int(event.x_root - self._drag_offset_x), 
                      int(event.y_root - self._drag_offset_y))
            return True
        return False

    def _show_mode_menu(self, event):
        """Show mode selection menu on right-click."""
        menu = Gtk.Menu()
        
        current_mode = self._config.current_mode
        
        for mode_key, mode_desc in MODES.items():
            item = Gtk.MenuItem(label=f"{'✓ ' if mode_key == current_mode else '  '}{mode_key}: {mode_desc}")
            item.connect("activate", self._on_mode_selected, mode_key)
            menu.append(item)
        
        menu.show_all()
        menu.popup(None, None, None, None, event.button, event.time)
    
    def _on_mode_selected(self, widget, mode_key):
        """Handle mode selection from menu."""
        logger.info(f"Switching to mode: {mode_key}")
        self._config.current_mode = mode_key
        self.queue_draw()  # Redraw to update mode indicator

    def _on_enter(self, widget, event):
        self._hover = True
        self.queue_draw()

    def _on_leave(self, widget, event):
        self._hover = False
        self.queue_draw()

    def reset_to_idle(self):
        """Reset the overlay to idle state (call from main thread via GLib.idle_add)."""
        self.set_state(self.STATE_IDLE)
