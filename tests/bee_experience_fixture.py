"""Loopback-only UI harness. Not imported by the deployed app.

Existing synthetic Member/Firebase fixture and a fresh local SQLite file;
no Neon, credentials, migrations, quota resets, or real model calls.
"""
from browser_fixture import app
import asyncio
import advisor.graph as graph

original=graph.demo_reply
def long_reply(state):
    reply=original(state)
    if state['message'].startswith('QA:'):
        intro='**DỮ LIỆU KIỂM THỬ TỔNG HỢP · KHÔNG PHẢI DEEPSEEK LIVE.** Mình có thể bắt đầu bằng một hoạt động nhỏ và an toàn.'
        evidence='\n\n## Căn cứ từ câu trả lời của bạn\n\nEm đã chia sẻ rằng mình thích tìm hiểu và kiên nhẫn thử lại. Đây chỉ là dữ liệu tổng hợp cho kiểm thử trình bày.'
        steps='\n\n## Những hoạt động có thể thử'
        for title in ['Hỏi một người bạn','Quan sát công việc thực tế','Thử một hoạt động ở trường','Ghi lại điều vừa học']:
            steps+='\n\n### '+title+'\n\n'+('Em có thể chọn một việc gần gũi, hỏi thầy cô khi cần và ghi lại điều khiến mình tò mò. Không cần kết luận ngay về nghề phù hợp. '*3)
        reply['answer']=intro+evidence+steps+'\n\n## Kết luận\n\nKẾT LUẬN PHẢI LUÔN HIỆN. Đây là bài kiểm tra giữ nguyên toàn văn, không phải lời khuyên nghề nghiệp LIVE.'
    return reply
graph.demo_reply=long_reply

@app.middleware('http')
async def processing_feedback(request,call_next):
    if request.url.path.endswith('/analysis') or request.url.path=='/api/ai/chat':
        await asyncio.sleep(.4)
    return await call_next(request)
