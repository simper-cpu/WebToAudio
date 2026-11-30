import asyncio
import time 

async def download_chapter(task_id: int, sem: asyncio.Semaphore):
    print(f"[{time.strftime('%X')}] Task {task_id}: In queue")
    async with sem: 
        print(f"[{time.strftime('%X')}] ---> Task {task_id}: Inside, start downloading")
        await asyncio.sleep(2)
    print(f"[{time.strftime('%X')}] ---> Task {task_id}: Download successfully")

async def main():
    sem = asyncio.Semaphore(4)
    task_list = [
        download_chapter(task_id, sem)
        for task_id in range(1,11)
    ]
    await asyncio.gather(*task_list)

asyncio.run(main())
