#!/usr/bin/python
# Make a table of contents for a markdown file

import sys

TOC_COMMENT_BEGIN = '<!--- Begin Auto Generated TOC --->'
TOC_COMMENT_END = '<!--- End Auto Generated TOC --->'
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
inOldToc = False
oldTocFirst = -1
oldTocLast = -1
newToc = []
inQuote = False
for idx, line in enumerate(lines):
	# If there is already a pregenerated table of contents,
	# locate it here. Skip scanning it for headings and
	# remember its location to strip out later
	if inQuote:
		if line.startswith(QUOTE_PREFIX):
			inQuote = False
			
		# Otherwise ignore contents
		continue
	elif line.startswith(QUOTE_PREFIX):
		inQuote = True
		continue
	elif line.startswith(TOC_COMMENT_BEGIN):
		inOldToc = True
		oldTocFirst = idx
	elif line.startswith(TOC_COMMENT_END):
		inOldToc = False
		oldTocLast = idx
		
	if not inOldToc and line.startswith('#'):
		count = 0
		while line[count + 1] == '#':
			count += 1
		
		newToc += [ ( count, line[count + 1:].strip() ) ]

# Strip out old table of contents
if oldTocFirst != -1 and oldTocLast != -1:
	del lines[oldTocFirst:oldTocLast + 1]

# Rewrite the file
with open(sys.argv[1], 'w') as file:
	# Write the new table of contents
	currentLevel = 0
	file.write(TOC_COMMENT_BEGIN + '\n')
	file.write('# Contents\n')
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
	file.write(TOC_COMMENT_END + '\n')

	# write the old content
	for line in lines:
		file.write(line)

