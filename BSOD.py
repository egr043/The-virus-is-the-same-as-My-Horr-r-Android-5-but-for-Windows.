import ctypes
import time
import winsound
import os
import threading

start_time = time.time()
STATUS_ASSERTION_FAILURE = 0xC0000420
media_path = r"C:\Windows\Media"
error_sound = os.path.join(media_path, "Windows Foreground.wav")



def trigger_bsod():
    while time.time() - start_time < 1:
        # Воспроизводим звук асинхронно (SND_ASYNC), чтобы не ждать его завершения
        winsound.PlaySound("SystemHand", winsound.SND_ALIAS | winsound.SND_ASYNC)
        time.sleep(0.1)  # Частота "заикания"

    # Полная остановка всех звуков после цикла
    winsound.PlaySound(None, winsound.SND_PURGE)
    winsound.MessageBeep(winsound.MB_ICONHAND)
    if os.path.exists(error_sound):
        # SND_FILENAME означает, что мы передаем путь к файлу
        winsound.PlaySound(error_sound, winsound.SND_FILENAME)
    else:
        # Если файл не найден, используем системный псевдоним
        winsound.PlaySound("SystemHand", winsound.SND_ALIAS)
    time.sleep(2)
    def show_error_window():
            # Функция для вызова стандартного окна ошибки Windows
        ctypes.windll.user32.MessageBoxW(0, "System Error: 0x0000005", "Windows Critical Error", 0x10)
        start_glitch()

    def start_glitch():
            print("Начало имитации сбоя...")
            start_time = time.time()

            while time.time() - start_time < 3:
                # 1. Запускаем звук (асинхронно)
                winsound.PlaySound("SystemHand", winsound.SND_ALIAS | winsound.SND_ASYNC)

                # 2. Запускаем окно ошибки в отдельном потоке (чтобы код не ждал нажатия ОК)
                threading.Thread(target=show_error_window, daemon=True).start()

                # 3. Короткая пауза для эффекта лавины
                time.sleep(0.2)

            # Останавливаем звук
            winsound.PlaySound(None, winsound.SND_PURGE)
            print("Сбой окончен. (Окна останутся открытыми, их нужно закрыть вручную)")
    time.sleep(2)
    try:
        # Получаем доступ к ntdll
        ntdll = ctypes.windll.ntdll

        # Переменные для хранения результата
        enabled = ctypes.c_bool()
        response = ctypes.c_uint()

        # 1. Получаем привилегию на вызов "Hard Error"
        # 19 — это Privilege ID для SeShutdownPrivilege
        ntdll.RtlAdjustPrivilege(19, True, False, ctypes.byref(enabled))

        # 2. Вызываем ошибку
        # Параметры: код ошибки, количество параметров, маска, параметры, тип ответа, указатель на ответ
        ntdll.NtRaiseHardError(
            STATUS_ASSERTION_FAILURE,
            0, 0, 0, 6,
            ctypes.byref(response)
        )
    except Exception as e:
        try:
            while True:
                # SND_ASYNC позволяет коду идти дальше, не дожидаясь конца звука
                winsound.PlaySound("SystemHand", winsound.SND_ALIAS | winsound.SND_ASYNC)
                time.sleep(0.12)  # Интервал подобран для эффекта "треска"
        except KeyboardInterrupt:
            winsound.PlaySound(None, winsound.SND_PURGE)
        print(f"Ошибка при попытке вызова BSOD: {e}")


if __name__ == "__main__":
    print("Внимание! BSOD и ошибки начнутся через 5 секунд...")
    time.sleep(5)
    trigger_bsod()