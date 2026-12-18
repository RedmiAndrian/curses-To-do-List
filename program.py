import curses
import os
from pathlib import Path
from curses.textpad import rectangle
from curses.textpad import Textbox

def open_file_selector(stdscr):
	stdscr.clear()
	stdscr.addstr(5, 5, "Choose Which File You Wish to Open (Omit /home/yen/Documents/)")
	stdscr.addstr(6, 5, "Open File: ")
	curses.flushinp()
	curses.echo()
	file_to_be_open_raw = stdscr.getstr(6,17)
	curses.noecho()
	file_to_be_open = file_to_be_open_raw.decode("utf-8")
	stdscr.addstr(7,5, f"File Selected: {file_to_be_open}")
	return file_to_be_open

def change_status(file_to_open, entry, entries):
	a = open(file_to_open, "w")
	for i in range(len(entries)):
		if i == entry:
			if entries[i][1] == " ":
				a.write(entries[i][0] + "/X")
			else:
				a.write(entries[i][0] + "/ ")
		else:
			a.write(entries[i][0] + "/" + entries[i][1])
		if i + 1 != len(entries):
			a.write("\n")
	a.close()

def add_entry(file_to_open, entry):
	a = open(file_to_open, "a+")
	a.seek(0)
	if a.read(1) != "":
		a.write("\n")
	a.write(entry + "/ ")
	a.close()

def delete_entry(file_to_open, entry, entries):
	a = open(file_to_open, "w")
	count = 0
	row, cols = len(entries) - 1, (len(entries)-1) * 2
	remaining = [[0 for _ in range(cols)] for _ in range(row)]
	for i in range(len(entries)):
		if i != entry:
			remaining[count][0] = entries[i][0]
			remaining[count][1] = entries[i][1]
			count = count + 1
	for i in range(len(remaining)):
		a.write(remaining[i][0] + "/" + remaining[i][1])
		if i + 1 != len(remaining):
			a.write("\n")
	a.close()

def open_file_todo(stdscr, file_to_be_open):
	file_open = Path(str(Path.home()) + "/Documents/" + file_to_be_open)
	if file_open.exists() and file_open.is_file():
		a = open(str(file_open), "a+")
		a.seek(0)
		reading = a.read().splitlines()
		row, cols = len(reading), len(reading) * 2
		entries = [[0 for _ in range(cols)] for _ in range(row)]
		for i in range(len(reading)):
			task, status = reading[i].split("/")
			entries[i][0] = str(task)
			entries[i][1] = str(status)
		a.close()
	else:
		a = open(str(file_open), "a+")
		reading = a.read().splitlines()
		row, cols = len(reading), len(reading) * 2
		entries = [[0 for _ in range(cols)] for _ in range(row)]
		for i in range(len(reading)):
			task, status = reading[i].split("/")
			entries[i][0] = str(task)
			entries[i][1] = str(status)
		a.close()
	
	stdscr.clear()
	stdscr.addstr(5,5, "Todo List: c to change status, a to add, d to delete")
	cursor_y = 7
	current_option = 0
	mode = ("viewing", "status_change", "deleting", "adding")
	current_mode = mode[0]
	stdscr.addstr(4, 5, "Current mode: viewing")	
	for i in range(row):
		stdscr.addstr(cursor_y , 5, entries[i][0] + " [" + entries[i][1] + "]")
		cursor_y = cursor_y + 1
	while True:
		for i in range(row):
			if i != current_option:
				stdscr.addstr(i + 7, 2, "  ")
			else:
				stdscr.addstr(i + 7, 2, ">>")
			stdscr.refresh()
		key_press = stdscr.getkey()
		if key_press == "KEY_DOWN":
			if current_option + 1 >= row:
				current_option = 0
			else:
				current_option = current_option + 1
		elif key_press == "KEY_UP":
			if current_option - 1 < 0:
				current_option = row - 1
			else:
				current_option = current_option - 1
		elif key_press in ("\n", "\r", "KEY_Enter"):
			match current_mode:
				case "status_change":
					change_status(str(file_open), current_option, entries)
					a = open(str(file_open), "r")
					reading = a.read().splitlines()
					row, cols = len(reading), len(reading) * 2
					entries = [[0 for _ in range(cols)] for _ in range(row)]
					for i in range(len(reading)):
						task, status = reading[i].split("/")
						entries[i][0] = str(task)
						entries[i][1] = str(status)
					a.close()
					cursor_y = 7
					stdscr.clear()
					stdscr.addstr(5,5, "Todo List: c to change status, a to add, d to delete")
					stdscr.addstr(4, 5, "Current mode: " + current_mode)
					for i in range(row):
						stdscr.addstr(cursor_y , 5, entries[i][0] + " [" + entries[i][1] + "]")
						cursor_y = cursor_y + 1
				case "deleting":
					delete_entry(str(file_open), current_option, entries)
					a = open(str(file_open), "r")
					reading = a.read().splitlines()
					row, cols = len(reading), len(reading) * 2
					entries = [[0 for _ in range(cols)] for _ in range(row)]
					for i in range(len(reading)):
						task, status = reading[i].split("/")
						entries[i][0] = str(task)
						entries[i][1] = str(status)
					a.close()
					cursor_y = 7
					stdscr.clear()
					stdscr.addstr(5,5, "Todo List: c to change status, a to add, d to delete")
					current_mode = mode[0]
					stdscr.addstr(4, 5, "Current mode: " + current_mode)
					for i in range(row):
						stdscr.addstr(cursor_y , 5, entries[i][0] + " [" + entries[i][1] + "]")
						cursor_y = cursor_y + 1
				case _:
					pass
		elif key_press == "c":
			current_mode = mode[1]
			stdscr.addstr(4, 5, "Current mode: " + current_mode + "          ")
		elif key_press == "v":
			current_mode = mode[0]
			stdscr.addstr(4, 5, "Current mode: " + current_mode + "          ")
		elif key_press == "a":
			current_mode = mode[3]
			stdscr.addstr(row+7+1, 5, "Adding new entry: ")
			curses.flushinp()
			curses.echo()
			new_entry_raw = stdscr.getstr()
			curses.noecho()
			new_entry = new_entry_raw.decode("utf-8")
			add_entry(str(file_open), new_entry)
			a = open(str(file_open), "r")
			reading = a.read().splitlines()
			row, cols = len(reading), len(reading) * 2
			entries = [[0 for _ in range(cols)] for _ in range(row)]
			for i in range(len(reading)):
				task, status = reading[i].split("/")
				entries[i][0] = str(task)
				entries[i][1] = str(status)
			a.close()
			cursor_y = 7
			stdscr.clear()
			stdscr.addstr(5,5, "Todo List: c to change status, a to add, d to delete")
			current_mode = mode[0]
			stdscr.addstr(4, 5, "Current mode: " + current_mode)
			for i in range(row):
				stdscr.addstr(cursor_y , 5, entries[i][0] + " [" + entries[i][1] + "]")
				cursor_y = cursor_y + 1
		elif key_press == "d":
			current_mode = mode[2]
			stdscr.addstr(4, 5, "Current mode: " + current_mode + "         ")
		elif key_press == "q":
			break

def main(stdscr):
	curses.curs_set(0)
	stdscr.clear()
	rectangle(stdscr, 4, 1, 11, 46)
	stdscr.addstr(5,5,"Welcome to ToDo Ncurses in Python!")
	stdscr.addstr(6,5,"Menu Selection")
	x = ["Start", "Quit"]
	current_row = 8
	for i in x:
		stdscr.addstr(current_row, 5, i)
		current_row = current_row + 1
	
	current_option = 1
	while True:
		match current_option:
			case 1:
				stdscr.addstr(8, 2, ">>")
				stdscr.addstr(9, 2, "  ")
			case 2:
				stdscr.addstr(8, 2, "  ")
				stdscr.addstr(9, 2, ">>")

		stdscr.refresh()
		key_press = stdscr.getkey()
		if key_press == "KEY_DOWN":
			if current_option + 1 >= len(x) + 1:
				current_option = 1
			else:
				current_option = current_option + 1
		elif key_press == "KEY_UP":
			if current_option - 1 <= 0:
				current_option = 2
			else:
				current_option = current_option - 1
		elif key_press in ("\n", "\r", "KEY_ENTER"):
			if current_option == 1:
				file_to_open = open_file_selector(stdscr)
				open_file_todo(stdscr, file_to_open)
			break



curses.wrapper(main)
