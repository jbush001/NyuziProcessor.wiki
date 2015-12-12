#!/usr/bin/python
# Make a table of contents for a markdown file
# ./make_sidebar <markdownfile>
# It will automatically generate _Sidebar.md
#

import sys

QUOTE_PREFIX = '```'

def convertToAnchor(str):
	anchor=''
	for x in str:
		if x == ' ':
			anchor += '-'
		elif x not in '/#':
			anchor += x.lower()

	return anchor

# Read file
with open(sys.argv[1]) as file:
	lines = file.readlines()

# Find topic headings
newToc = []
for idx, line in enumerate(lines):
	if line.startswith('#'):
		count = 0
		while line[count + 1] == '#':
			count += 1

		newToc += [ ( count, line[count + 1:].strip() ) ]

# Write sidebar
with open('_Sidebar.md', 'w') as file:
	# Write the new table of contents
	currentLevel = 0
	for level, name in newToc:
		newLine = ''
		if level > currentLevel:
			file.write((currentLevel * '  ') + '<ul>\n')
		elif level < currentLevel:
			file.write((level * '  ') + '</ul>\n')

		currentLevel = level
		file.write((currentLevel * '  ') + '<li><a href="#' + convertToAnchor(name)
			+ '">' + name + '</a></li>\n')

	file.write('</ul>\n')

