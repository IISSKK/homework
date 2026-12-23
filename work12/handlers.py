from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from keybords import answer_keyboard, restart_keyboard
from questions import QUESTIONS

router = Router('quiz')

class Quiz(StatesGroup):
    answering = State()

def question_text(index: int) -> str:
    return f'Вопрос {index + 1} из{len(QUESTIONS)}\n\n{QUESTIONS[index]['text']}'

async def start_quiz(message: Message, state:FSMContext):
    await state.clear()
    await state.set_state(Quiz.answering)
    await state.update_data(index=0, score=0)

    sent = await message.answer(question_text(0),
    reply_markup=answer_keyboard(0))

    await state.update_data_data(message_id=sent.message_id)

@router.message(CommandStart())
async def cmd_start(message:Message, state:FSMContext):
    await start_quiz(message, state)

@router.message(Command('cancel'))
async def cmd_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        await message.answer("Сейчас нечего отменять. Начать тест: /start")
        return

    await state.clear()
    await message.answer('Тест прерван. Начать тест:/start')
    return

@router.callback_query(Quiz.answering, F.data.startswith("answer:"))
async def process_answer(callback: CallbackQuery, state: FSMContext):
    _, question_index, option = callback.data.split(':')
    question_index, option = int(question_index), int(option)

    data = await state.get_data()

    if question_index != data["index"] or callback.message.message_id !=data.get("message_id"):
        await callback.answer("Эта кнопка уже не активна.")
        return
    is_correct = option == QUESTIONS[question_index]['correct']
    score = data["score"] + int(is_correct)
    next_index = question_index + 1

    await state.update_data(index=next_index, score=score)
    await callback.answer("✅ Верно!" if is_correct else "❌ Неверно")

    if next_index < len(QUESTIONS):
        await callback.message.edit_text(question_text(next_index),
        reply_markup=answer_keyboard(next_index),
        )
        return
    await state.clear()
    await callback.message.edit_text(
        f"Тест окончен!\nПравильных ответов::{score} из {len(QUESTIONS)}",
        reply_markup=restart_keyboard(),
    )

@router.callback_query(F.data == "restart")
async def process_restart(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await start_quiz(callback.message, state)

@router.callback_query(F.data.startswith("answer:"))
async def process_answer(callback: CallbackQuery):
    await callback.answer("Тест не активен. Начните занова: /start", show_alert=True)