"""J.A.R.V.I.S Windows voice assistant entry point."""
from __future__ import annotations
import sys
from core.executor import execute_plan
from core.logger import logger
from core.router import Router
from memory.store import add_conversation
from tools.reminders import check_due
from voice.listener import listener
from voice.speaker import speaker

def banner():
    print("=" * 45); print("          J.A.R.V.I.S"); print("      NATURAL LANGUAGE AI SYSTEM"); print("=" * 45)

def handle(router: Router, user_text: str) -> bool:
    print(f"You: {user_text}")
    task_plan=router.plan(user_text)
    print("\nJARVIS BRAIN")
    for index, item in enumerate(task_plan.get("actions", []), 1): print(f"   Action {index}: {item.get('action')} | Target: {item.get('target')}")
    print(f"   Confidence: {task_plan.get('confidence', 0):.2f}")
    try: exit_requested, reply=execute_plan(task_plan.get("actions"))
    except Exception as exc:
        logger.exception("Action execution failed"); exit_requested, reply=False, f"I ran into a {type(exc).__name__} while executing that."
    reply=reply or task_plan.get("reply") or "Done."
    print(f"JARVIS: {reply}")
    # Do not re-open the microphone while JARVIS is speaking: besides preventing
    # self-recognition, this guarantees every queued reply has actually played.
    speaker.speak_and_wait(reply, timeout=45)
    try: add_conversation(user_text, reply, task_plan)
    except Exception: logger.warning("Conversation save failed.", exc_info=False)
    return exit_requested

def main():
    banner(); router=Router(); greeting="Hello. My natural language computer control systems are online."
    print(f"JARVIS: {greeting}"); speaker.speak_and_wait(greeting, timeout=15)
    if len(sys.argv) > 2 and sys.argv[1] == "--text":
        handle(router, " ".join(sys.argv[2:])); speaker.shutdown(); return
    listener.calibrate()
    try:
        while True:
            try:
                for item in check_due():
                    reminder=f"Reminder: {item['text']}"; print(f"JARVIS reminder: {reminder}"); speaker.speak_and_wait(reminder, timeout=45)
            except Exception: logger.warning("Reminder check failed.", exc_info=False)
            user_text=listener.listen()
            if not user_text: continue
            if handle(router, user_text): break
    except KeyboardInterrupt: print("\nJARVIS interrupted.")
    finally:
        speaker.shutdown(); print("J.A.R.V.I.S OFFLINE")

if __name__ == "__main__": main()
