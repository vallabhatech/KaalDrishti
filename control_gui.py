"""Analyst console for generating and reviewing synthetic lab events."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

import requests

from config import API_TOKEN, CLOUD_ENDPOINT
from main import SCENARIOS, build_event


def format_alert_response(response: requests.Response) -> str:
    """Format accepted alert fields without implying a model score."""
    try:
        payload = response.json()
    except ValueError:
        return f"HTTP {response.status_code}: {response.text}"

    if response.status_code != 202 or not isinstance(payload, dict):
        return f"HTTP {response.status_code}: {response.text}"

    detection = payload.get("detection") or {}
    event_type = payload.get("event_type")
    event_lines = [
        "Alert accepted",
        f"Event ID: {payload.get('event_id', 'not returned')}",
        f"Event type: {event_type or 'not returned'}",
        "Event timestamp: API receipt time (UTC)",
        f"Received at: {payload.get('received_at', 'not returned')}",
        f"Rule fired: {detection.get('rule_id', 'not returned')}",
        f"Alert title: {detection.get('title', 'not returned')}",
        f"Reason: {detection.get('reason', 'not returned')}",
        f"Severity (configured impact category): {detection.get('severity', 'not returned')}",
        f"ATT&CK reference: {detection.get('technique', 'not returned')}",
        (
            "Decision input: exact event_type match; no feature extraction, "
            "model score, or numeric threshold."
        ),
    ]
    return "\n".join(event_lines)


def run_gui() -> None:
    root = tk.Tk()
    root.title("KaalDrishti — Analyst Console")
    root.geometry("700x470")

    tk.Label(root, text="KaalDrishti Analyst Console", font=("Segoe UI", 18, "bold")).pack(
        pady=14
    )
    tk.Label(root, text="Send a predefined synthetic event and review its matched rule.").pack()

    scenario = tk.StringVar(value=SCENARIOS[0][0])
    tk.OptionMenu(root, scenario, *(name for name, _ in SCENARIOS)).pack(pady=12)

    output = tk.Text(root, height=16, width=82)
    output.pack(padx=16, pady=8)

    def send() -> None:
        if not API_TOKEN:
            messagebox.showwarning("Configuration", "Set KAALDRISHTI_API_TOKEN first.")
            return
        description = dict(SCENARIOS)[scenario.get()]
        event = build_event(scenario.get(), description)
        try:
            response = requests.post(
                CLOUD_ENDPOINT,
                json=event,
                headers={"X-API-Key": API_TOKEN},
                timeout=10,
            )
            output.insert("end", f"{format_alert_response(response)}\n\n")
        except requests.RequestException as exc:
            messagebox.showerror("Delivery failed", str(exc))

    tk.Button(root, text="Generate & Match Rule", command=send, width=24).pack(pady=10)
    tk.Button(root, text="Exit", command=root.destroy, width=24).pack()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
