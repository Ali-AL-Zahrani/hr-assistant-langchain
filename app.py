import gradio as gr
from hr_assistant import stream_assistant


demo = gr.ChatInterface(
    fn=stream_assistant,  # generator -> Gradio streams the output
    title="AI-Powered HR Assistant",
    description="Ask about employee details, leave balance, interview questions, or company policies.",
    examples=[
        "What is the leave balance for employee E12345?",
        "Now give me his full details",
        "What is the company policy on remote work?",
        "Generate interview questions for a Software Engineer",
    ],
)

if __name__ == "__main__":
    demo.launch()
