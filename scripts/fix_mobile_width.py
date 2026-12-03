from pathlib import Path

old_main = """  <!-- MAIN CATALOG CONTENT -->
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex-1 space-y-6">"""
new_main = """  <!-- MAIN CATALOG CONTENT -->
  <main class="w-full max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 py-6 sm:py-8 flex-1 space-y-6 overflow-x-hidden">"""

old_panel = """    <!-- FILTER & SORT CONTROLS -->
    <div class="light-panel rounded-2xl p-5 space-y-4">
      
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        
        <!-- Filter Tabs -->
        <div class="flex items-center gap-2 overflow-x-auto thumb-scroll pb-1 flex-1">"""
new_panel = """    <!-- FILTER & SORT CONTROLS -->
    <div class="light-panel rounded-2xl p-3.5 sm:p-5 space-y-4 w-full overflow-hidden">
      
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 w-full min-w-0">
        
        <!-- Filter Tabs -->
        <div class="flex items-center gap-2 overflow-x-auto thumb-scroll pb-1 w-full lg:flex-1 min-w-0">"""

for p in [Path('frontend/public/index.html'), Path('public/index.html'), Path('index.html')]:
    if p.exists():
        txt = p.read_text(encoding='utf-8').replace('\r\n', '\n')
        txt = txt.replace(old_main, new_main).replace(old_panel, new_panel)
        p.write_text(txt, encoding='utf-8')
        print("Updated mobile layout on", p)
