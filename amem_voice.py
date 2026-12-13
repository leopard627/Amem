"""Per-call integrations. Construct one recorder per consenting participant."""
from queue import Full, Queue
from threading import Lock, Thread
from uuid import uuid4
from amem_capture import capture


class VoiceMemory:
    def __init__(self, client, session, *, consent):
        if not session:
            raise ValueError("A stable call ID is required")
        self.client = client
        self.session = session
        self._consent = consent is True
        self._closed = False
        self._lock = Lock()
        self._queue = Queue(maxsize=32)
        self.failed = self.dropped = self.skipped = 0
        self._thread = Thread(target=self._work, daemon=True)
        self._thread.start()

    def _work(self):
        while True:
            item = self._queue.get()
            try:
                if item is None:
                    return
                source, role, text, event_id = item
                if not capture(self.client, source, self.session, role, text, consent=self._consent, event_id=event_id):
                    self.skipped += 1
            except Exception:
                self.failed += 1
            finally:
                self._queue.task_done()

    def _submit(self, source, role, text, event_id=""):
        with self._lock:
            if self._closed or not self._consent:
                return
            if not isinstance(text, str) or len(text) > 2048:
                self.dropped += 1
                return
            try:
                # ElevenLabs callbacks have no occurrence ID. Two separate "yes" replies
                # need different identities. The single consumer preserves callback order.
                self._queue.put_nowait((source, role, text, event_id or uuid4().hex))
            except Full:
                self.dropped += 1

    def close(self):
        with self._lock:
            if self._closed:
                return
            self._closed = True
        self._queue.put(None)
        self._thread.join()

    def livekit(self, session):
        def message(event):
            item = event.item
            if item.type == "message" and item.role in ("user", "assistant"):
                self._submit("livekit", item.role, item.text_content, item.id)
        session.on("conversation_item_added", message)
        return message

    def elevenlabs(self):
        return {"callback_user_transcript": lambda text: self._submit("elevenlabs", "user", text),
                "callback_agent_response": lambda text: self._submit("elevenlabs", "assistant", text)}

    def pipecat(self, *, participant):
        from pipecat.frames.frames import TranscriptionFrame
        from pipecat.processors.frame_processor import FrameProcessor
        if not participant:
            raise ValueError("A bound participant ID is required")
        memory = self

        class TranscriptProcessor(FrameProcessor):
            async def process_frame(self, frame, direction):
                await super().process_frame(frame, direction)
                if isinstance(frame, TranscriptionFrame) and frame.finalized and frame.user_id == participant:
                    memory._submit("pipecat", "user", frame.text, str(frame.timestamp))
                await self.push_frame(frame, direction)
        return TranscriptProcessor()
