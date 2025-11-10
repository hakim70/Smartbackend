import asyncio
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from shared.model.log.log_request import LogRequest
from shared.model.log.log import Log

class SharedService:
    def __init__(self, db: AsyncSession, log_file_path: str = "logs.txt"):
        self.db = db
        self.log_file_path = log_file_path
        self._header_ensured = False  # Flag to ensure header is only written once
       

    async def _ensure_header(self):
        """Ensure the log file has the header line."""
        if self._header_ensured:
            return
            
        def check_and_write():
            with open(self.log_file_path, "a+") as f:
                f.seek(0)
                first_line = f.readline()
                if not first_line:
                    f.write(
                        f"{'ACTOR':<120} {'ACTION':<25} {'TARGET_TYPE':<25} {'TARGET':<100} {'DATE'}\n"
                    )
        
        await asyncio.to_thread(check_and_write)
        self._header_ensured = True

    async def _write_log_to_file(self, actor: str, action: str, target_type: str, target: str, date: datetime):
        """Write formatted log entry to file asynchronously."""
        # Ensure header exists before writing log
        await self._ensure_header()
        
        date_str = date.strftime("%Y-%m-%d %H:%M:%S")
        line = f"{actor:<120} {action:<25} {target_type:<25} {target:<100} {date_str}\n"
        
        def write():
            with open(self.log_file_path, "a") as f:
                f.write(line)
        
        await asyncio.to_thread(write)

    async def CreateLog(self, request: LogRequest.create_log_request):
        new_log = Log(
            actor=request.actor,
            target=request.target,
            action=request.action,
            target_type=request.target_type,
            date=datetime.now()
        )
        
        self.db.add(new_log)
        await self.db.commit()
        await self.db.refresh(new_log)
        
        try:
            await self._write_log_to_file(
                new_log.actor,
                new_log.action,
                new_log.target_type,
                new_log.target,
                new_log.date
            )
        except Exception as e:
            print(f"Error writing log to file: {e}")
        
        return new_log

    async def UpdateLog(self, request: LogRequest.update_log_request):
        new_log = Log(
            actor=request.actor,
            target=request.target,
            action=request.action,
            target_type=request.target_type,
            date=datetime.now()
        )
        
        self.db.add(new_log)
        await self.db.commit()
        await self.db.refresh(new_log)
        
        try:
            await self._write_log_to_file(
                new_log.actor,
                new_log.action,
                new_log.target_type,
                new_log.target,
                new_log.date
            )
        except Exception as e:
            print(f"Error writing log to file: {e}")
        
        return new_log

    async def DeleteLog(self, request: LogRequest.delete_log_request):
        new_log = Log(
            actor=request.actor,
            target=request.target,
            action=request.action,
            target_type=request.target_type,
            date=datetime.now()
        )
        
        self.db.add(new_log)
        await self.db.commit()
        await self.db.refresh(new_log)
        
        try:
            await self._write_log_to_file(
                new_log.actor,
                new_log.action,
                new_log.target_type,
                new_log.target,
                new_log.date
            )
        except Exception as e:
            print(f"Error writing log to file: {e}")
        
        return new_log

    async def getLogs(self):
        result = await self.db.execute(select(Log))
        return result.scalars().all()