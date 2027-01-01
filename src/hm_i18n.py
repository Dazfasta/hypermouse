"""Hypermouse translations.

Add a language: make locale/<code>.txt with one translation per line, in the same order as
the English texts in SV below (keep {} placeholders). Swedish lives in SV itself."""
import os

SV = {
    # app / allmänt
    "Default": "Standard", "Action": "Handling", "Click": "Klick", "Disabled": "Avstängd",
    "Next profile": "Nästa profil", "Normal button": "Vanlig knapp", "Choose": "Välj",
    "Pick from a list": "Välj i en lista", "Press a key…": "Tryck en tangent…",
    "Common action": "Vanlig handling", "Key or shortcut": "Tangent eller kortkommando",
    "Mouse click": "Musklick", "Do nothing (disable button)": "Gör inget (stäng av knappen)",
    "Tap / hold (two actions)": "Kort / långt tryck (två handlingar)",
    "Hold down (press again to let go)": "Håll nere (tryck igen för att släppa)",
    "Macro (several keys)": "Makro (flera tangenter)", "Turbo (hold = repeat)": "Turbo (håll = upprepa)",
    "Type text": "Skriv text", "Switch to next profile": "Byt till nästa profil",
    "Run command / script": "Kör kommando / skript",
    "Cancel": "Avbryt", "Save": "Spara", "Does": "Gör",
    "Letters a–z, digits, space, . , ! and new line.": "Bokstäver a–z, siffror, mellanslag, . , ! och ny rad.",
    "Text to type": "Text som skrivs",
    "A quick press does one thing, holding the button does another.":
        "Ett kort tryck gör en sak, ett långt tryck gör en annan.",
    "Tap": "Kort tryck", "Hold": "Långt tryck", "Hold longer than (ms)": "Håll längre än (ms)",
    "Press once and the key stays held down (great for auto-walk). ":
        "Tryck en gång så hålls tangenten nere (perfekt för autowalk). ",
    "Press again to let go.": "Tryck igen för att släppa.", "Holds down": "Håller nere",
    "Switches between the profiles that share the program you are in. ":
        "Byter mellan profilerna som gäller programmet du är i. ",
    "Make several profiles for the same program to use it.": "Gör flera profiler för samma program för att använda det.",
    "The button does nothing in this profile's programs.": "Knappen gör ingenting i profilens program.",
    "Click the button, then press the key or combination.": "Klicka på knappen och tryck sedan på tangenten eller kombinationen.",
    "Sends": "Skickar", "Keys in order": "Tangenter i ordning",
    "Click Record and press the keys one after another. ": "Klicka på Spela in och tryck på tangenterna en efter en. ",
    "Esc or Stop ends the recording.": "Esc eller Stopp avslutar inspelningen.",
    "Record": "Spela in", "Remove last key": "Ta bort sista tangenten", "Clear": "Rensa",
    "Record my pauses": "Spela in mina pauser", "Keep the pauses exactly as you press the keys":
        "Behåll pauserna precis som du trycker", "Pause between keys (ms)": "Paus mellan tangenter (ms)",
    "While you hold the mouse button, the key is pressed again and ":
        "Så länge du håller in musknappen trycks tangenten om och ",
    "again – like a turbo button. It stops when you let go.": "om igen, som en turboknapp. Det slutar när du släpper.",
    "Repeats": "Upprepar", "Presses per second": "Tryck per sekund",
    "Runs a command or a script file when you press the button ": "Kör ett kommando eller en skriptfil när du trycker på knappen ",
    "(with bash, as you).": "(med bash, som du).", "Command": "Kommando",
    "Choose a script file": "Välj en skriptfil", "Choose key": "Välj tangent", "Press keys…": "Tryck på tangenter…",
    "No keys yet": "Inga tangenter än", "Stop": "Stopp", "Choose a script": "Välj ett skript",
    "Not supported: ": "Stöds inte: ",
    # fönster
    "Reset all": "Återställ alla", "Set every button in this profile back to default":
        "Sätt tillbaka alla knappar i profilen till standard",
    "Export this profile…": "Exportera den här profilen…", "Export all profiles…": "Exportera alla profiler…",
    "Import profiles…": "Importera profiler…", "Save / load profiles": "Spara / ladda profiler",
    "Buttons": "Knappar", "Programs": "Program", "Settings": "Inställningar", "Profile": "Profil",
    "New profile": "Ny profil", "Rename profile": "Byt namn på profilen", "Delete profile": "Ta bort profilen",
    "Hypershift button": "Hypershift-knapp",
    "Hold it to give every other button a second binding": "Håll den så får alla andra knappar en andra funktion",
    "Applies to": "Gäller i", "Add program": "Lägg till program",
    "This profile's bindings only work in these programs. ": "Profilens knappar gäller bara i de här programmen. ",
    "Everywhere else the buttons work as usual.": "Överallt annars fungerar knapparna som vanligt.",
    "Profile on": "Profilen på", "Turn it off to keep the profile without using it":
        "Stäng av för att behålla profilen utan att använda den",
    "All programs": "Alla program",
    "Use this profile everywhere (program profiles still win in their programs)":
        "Använd profilen överallt (programprofiler går ändå före i sina program)",
    "Hypershift": "Hypershift", "Mouse speed (DPI)": "Mushastighet (DPI)", "DPI in this profile": "DPI i den här profilen",
    "0 = don't change. Goes back to normal when you leave the program.":
        "0 = ändra inte. Går tillbaka till det vanliga när du lämnar programmet.",
    "Mice": "Möss", "Bindings only apply to the mice switched on here. ": "Knapparna gäller bara mössen som är påslagna här. ",
    "Move a mouse to make it show up.": "Rör på en mus så dyker den upp.", "Layer": "Lager", "Normal": "Vanlig",
    "Side buttons 1–12 (MMO mice)": "Sidoknappar 1–12 (MMO-möss)",
    "Press a mouse button and its row lights up. Click a binding to choose a key, ":
        "Tryck på en musknapp så lyser dess rad. Klicka på en funktion för att välja tangent, ",
    "a macro, turbo or a script. ↺ = default.": "makro, turbo eller skript. ↺ = standard.",
    "Button {}": "Knapp {}", "Wheel and other buttons": "Hjul och andra knappar",
    "Binding scroll up/down replaces normal scrolling in that program.":
        "Ändrar du scroll upp/ner ersätts vanlig scroll i det programmet.",
    "Press a button on your mouse (or scroll) and it shows up here.": "Tryck på en knapp på musen (eller scrolla) så dyker den upp här.",
    "Scroll up": "Scroll upp", "Scroll down": "Scroll ner", "Wheel tilt left": "Hjul vänster", "Wheel tilt right": "Hjul höger",
    "Middle button": "Mittenknapp", "Back button": "Bakåtknapp", "Forward button": "Framåtknapp",
    "Extra button (forward)": "Extraknapp (framåt)", "Extra button (back)": "Extraknapp (bakåt)", "Extra button (task)": "Extraknapp (uppgift)",
    "Appearance": "Utseende", "Follow the device": "Följ enheten", "On": "På", "Dark mode": "Mörkt läge",
    "Language": "Språk", "Takes effect next time you open Hypermouse": "Gäller nästa gång du öppnar Hypermouse",
    "General": "Allmänt", "Notice when a profile becomes active": "Notis när en profil blir aktiv",
    "Show in tray": "Visa i systemfältet", "Icon in the top bar with quick on/off": "Ikon i panelen med snabb av/på",
    "Start at login": "Starta vid inloggning", "Turn mouse bindings on automatically when you log in":
        "Slå på musknapparna automatiskt när du loggar in",
    "Emergency stop shortcut": "Kortkommando för nödstopp", "Turns all mouse bindings off and on": "Stänger av och slår på alla musknappar",
    "Add a keyboard shortcut in your desktop settings that runs: hypermouse --toggle":
        "Lägg till ett kortkommando i skrivbordets inställningar som kör: hypermouse --toggle",
    "Advanced": "Avancerat", "Advanced features": "Avancerade funktioner",
    "Hypershift, tap/hold, macros, turbo, scripts, DPI and more": "Hypershift, kort/långt tryck, makron, turbo, skript, DPI med mera",
    "Normal mouse speed": "Vanlig mushastighet", "Normal DPI": "Vanlig DPI",
    "Used outside profiles with their own DPI. 0 = remember what the mouse had.":
        "Används utanför profiler med egen DPI. 0 = kom ihåg vad musen hade.",
    "Defaults for new bindings": "Standard för nya funktioner", "Turbo presses per second": "Turbo, tryck per sekund",
    "Macro pause between keys (ms)": "Makropaus mellan tangenter (ms)", "Backups": "Säkerhetskopior",
    "Automatic backups": "Automatiska säkerhetskopior",
    "Keeps the last 10 versions of your profiles. Restore with Import in the ⋮ menu.":
        "Sparar de 10 senaste versionerna av dina profiler. Återställ med Importera i menyn ⋮.",
    "Open backup folder": "Öppna mappen", "Service": "Tjänst", "Running": "Igång", "Stopped": "Stoppad",
    "Saved": "Sparat", "Could not save: {}": "Kunde inte spara: {}", "Hypershift key": "Hypershift-knapp",
    "Profile off": "Profilen av", "Applies to all programs": "Gäller alla program", "Applies to chosen programs": "Gäller valda program",
    "No programs yet": "Inga program än", "Add one with + – otherwise the profile is not used":
        "Lägg till med + – annars används inte profilen",
    "Remove program": "Ta bort programmet", "Back to default": "Tillbaka till standard",
    "A profile with that name already exists": "Det finns redan en profil med det namnet",
    "Profile created – choose its programs under Programs": "Profilen skapad – välj dess program under Program",
    "What is the game or program called?": "Vad heter spelet eller programmet?", "Create": "Skapa",
    "Renamed": "Namnet ändrat", "Rename": "Byt namn", "New name for the profile:": "Nytt namn på profilen:",
    "Delete profile {}?": "Ta bort profilen {}?",
    "Its bindings are removed. The buttons work as usual in those programs.":
        "Dess funktioner tas bort. Knapparna fungerar som vanligt i de programmen.",
    "Delete": "Ta bort", "Profile deleted": "Profilen borttagen", "Program removed": "Programmet borttaget",
    "Program added": "Programmet tillagt",
    "Pick from what is open right now. Start the game first if it is not listed.":
        "Välj bland det som är öppet nu. Starta spelet först om det inte finns med.",
    "Type the program's window class (your desktop does not let Hypermouse list windows":
        "Skriv programmets fönsterklass (ditt skrivbord låter inte Hypermouse lista fönster",
    " – install kdotool on KDE": " – installera kdotool på KDE",
    "No open windows found": "Inga öppna fönster hittades", "Missing? Type the window name here": "Saknas det? Skriv fönsternamnet här",
    "Pick window…": "Peka ut fönster…", "Add": "Lägg till",
    "Click on the program's window now…": "Klicka på programmets fönster nu…",
    "No window picked – switch to the program within 3 seconds": "Inget fönster valt – byt till programmet inom 3 sekunder",
    "Added: {}": "Tillagt: {}",
    "Reset all bindings in {}?": "Återställa alla funktioner i {}?",
    "Reset all bindings in {} (hypershift layer)?": "Återställa alla funktioner i {} (hypershift-lagret)?",
    "Every button works as usual in this profile's programs again.": "Alla knappar fungerar som vanligt i profilens program igen.",
    "All back to default": "Allt tillbaka till standard", "New button: {}": "Ny knapp: {}", "Off": "Av",
    "Hypershift (hold {})": "Hypershift (håll {})",
    "While you hold this button, the other buttons use their hypershift bindings. ":
        "Medan du håller den här knappen använder de andra knapparna sina hypershift-funktioner. ",
    "The button itself stops doing anything else in this profile.": "Knappen själv gör inget annat i den här profilen.",
    "Use": "Använd", "Hypershift: {}": "Hypershift: {}", "off": "av",
    "Export profiles": "Exportera profiler", "Exported {} profile(s)": "Exporterade {} profil(er)",
    "Could not export: {}": "Kunde inte exportera: {}", "Import profiles": "Importera profiler",
    "Imported {} profile(s)": "Importerade {} profil(er)", "Could not import: {}": "Kunde inte importera: {}",
    "Press the new key combination (with Ctrl, Alt or Super). Esc cancels.":
        "Tryck på den nya kombinationen (med Ctrl, Alt eller Super). Esc avbryter.",
    "Emergency stop: {}": "Nödstopp: {}", "Not connected right now": "Inte inkopplad just nu",
    "Found mouse: {}": "Hittade mus: {}", "Mice updated": "Möss uppdaterade",
    "No mouse selected – bindings are off": "Ingen mus vald – knapparna är avstängda",
    "Hypershift (hold": "Hypershift (håll",
    "xremap is not installed. Install the xremap package for your desktop (see README).":
        "xremap är inte installerat. Installera xremap-paketet för ditt skrivbord (se README).",
    "No access to your mouse. Log out and in again after installing (or run: sudo usermod -aG input $USER).":
        "Ingen åtkomst till musen. Logga ut och in efter installationen (eller kör: sudo usermod -aG input $USER).",
    "Some buttons of your mouse are blocked (side keypad). Run: sudo usermod -aG input $USER ":
        "Några av musens knappar är blockerade (sidoknappsats). Kör: sudo usermod -aG input $USER ",
    "– then log out and in again.": "– logga sedan ut och in igen.",
    "No access to /dev/uinput. Log out and in again after installing (the Hypermouse udev rule gives access).":
        "Ingen åtkomst till /dev/uinput. Logga ut och in efter installationen (Hypermouses udev-regel ger åtkomst).",
    # handlingar
    "Copy": "Kopiera", "Paste": "Klistra in", "Cut": "Klipp ut", "Undo": "Ångra", "Redo": "Gör om",
    "Select all": "Markera allt", "Back (browser, files)": "Bakåt (webbläsare, filer)",
    "Forward (browser, files)": "Framåt (webbläsare, filer)", "New tab": "Ny flik", "Close tab": "Stäng flik",
    "Reopen closed tab": "Öppna stängd flik igen", "Next tab": "Nästa flik", "Previous tab": "Föregående flik",
    "Refresh": "Uppdatera", "Zoom in": "Zooma in", "Zoom out": "Zooma ut", "Play / pause": "Spela / pausa",
    "Next track": "Nästa spår", "Previous track": "Föregående spår", "Volume up": "Volym upp",
    "Volume down": "Volym ner", "Mute": "Ljud av", "Screenshot": "Skärmdump", "Switch window": "Byt fönster",
    "Overview / app menu": "Översikt / appmeny", "Lock screen": "Lås skärmen", "Enter": "Enter",
    "Escape": "Escape", "Delete key": "Delete",
    "Left click": "Vänsterklick", "Double click": "Dubbelklick", "Right click": "Högerklick", "Middle click": "Mittenklick",
    "Tap: {} · Hold: {}": "Kort: {} · Långt: {}", "Hold down: {}": "Håll nere: {}",
    "Macro: {}": "Makro: {}", "Turbo: {} ({}/s)": "Turbo: {} ({}/s)", "Text: {}": "Text: {}", "Script: {}": "Skript: {}",
    # tray / notiser
    "No profile active": "Ingen profil aktiv", "Mouse bindings on": "Musknappar på", "Profile notices": "Profilnotiser",
    "Open Hypermouse": "Öppna Hypermouse", "Mouse bindings are OFF": "Musknapparna är AV", "Active: {}": "Aktiv: {}",
    "{} profile active": "Profilen {} aktiv", "Your mouse bindings for this program are on.": "Dina musknappar för det här programmet är på.",
    "Hypermouse OFF": "Hypermouse AV", "Hypermouse ON": "Hypermouse PÅ",
    "All mouse bindings are off. Press the shortcut again to turn them on.":
        "Alla musknappar är avstängda. Tryck på kortkommandot igen för att slå på dem.",
    "Your mouse bindings are active again.": "Dina musknappar är på igen.",
    "There is only one profile for this program.": "Det finns bara en profil för det här programmet.",
    "Switched profile.": "Profilen är bytt.",
    # andra musknappar (billiga möss)
    'Other buttons on your mouse': 'Andra knappar på musen',
    'Buttons your mouse sends as keys (common on budget mice). Press one and it shows up here.': 'Knappar som musen skickar som tangenter (vanligt på billiga möss). Tryck på en så dyker den upp här.',
    'Mouse key {}': 'Musknapp {}',
    # RGB
    'Lighting (RGB)': 'Belysning (RGB)',
    'Own colour in this profile': 'Egen färg i den här profilen',
    'Your normal lighting comes back when you leave the program.': 'Din vanliga belysning kommer tillbaka när du lämnar programmet.',
    'Colour per program': 'Färg per program',
    'Each profile can light up your mouse in its own colour. Leave this off if another app (OpenRGB, Polychromatic…) controls your lighting.': 'Varje profil kan lysa upp musen i sin egen färg. Låt det vara av om ett annat program (OpenRGB, Polychromatic…) styr belysningen.',
    'No mouse with adjustable lighting found.': 'Ingen mus med justerbar belysning hittades.',
    'Plugged in': 'Inkopplad',
    'Unplugged': 'Urkopplad',
    'Leave it off if another app (OpenRGB, Polychromatic…) controls your lighting.': 'Låt den vara av om ett annat program (OpenRGB, Polychromatic…) styr belysningen.',
    'Off – keep my own lighting': 'Av – behåll min egen belysning',
    'One colour for the whole computer': 'En färg för hela datorn',
    'Lighting': 'Belysning',
    'Colour': 'Färg',
    'Effect': 'Effekt',
    'Static colour': 'Fast färg',
    'Breathing': 'Pulserande',
    'Rainbow': 'Regnbåge',
    'Wave': 'Våg',
    'Ready-made colours': 'Färdiga färger',
    'Static': 'Fast',
    'One colour that stays on': 'En färg som lyser hela tiden',
    'The colour slowly fades in and out': 'Färgen tonas långsamt upp och ner',
    'Cycles through every colour': 'Växlar mellan alla färger',
    'Colours flow across the device': 'Färgerna flyter över enheten',
    'How the light behaves': 'Hur musen ska lysa',
    'Pick any colour you like': 'Välj vilken färg du vill',
    'Click a colour to use it': 'Klicka på en färg för att använda den',
    'Hypermouse leaves your lighting alone': 'Hypermouse rör inte din belysning',
    'Whole computer': 'Hela datorn',
    'Same light everywhere': 'Samma ljus överallt',
    'Per program': 'Per program',
    'Each program can have its own light': 'Varje program kan ha sitt eget ljus',
    'Give this program its own light': 'Ge det här programmet ett eget ljus',
    'Click, then press a key or mouse button': 'Klicka och tryck sedan på en tangent eller musknapp',
    'What this mouse button should do': 'Vad den här musknappen ska göra',
    'Pick a common action, like copy, volume or screenshot': 'Välj en vanlig handling, t.ex. kopiera, volym eller skärmdump',
    'Which mouse click the button sends': 'Vilket musklick knappen skickar',
    'This text is typed when you press the button': 'Den här texten skrivs när du trycker på knappen',
    'What happens on a quick press': 'Vad som händer vid ett snabbt tryck',
    'What happens when you hold the button': 'Vad som händer när du håller in knappen',
    'How long you hold before it counts as a hold. 1000 ms = 1 second.': 'Hur länge du håller innan det räknas som långt tryck. 1000 ms = 1 sekund.',
    'This key stays pressed until you press the button again': 'Tangenten hålls nere tills du trycker på knappen igen',
    'Click, then press the key or shortcut to send': 'Klicka och tryck sedan på tangenten eller kortkommandot som ska skickas',
    'Start recording, then press the keys in order': 'Börja spela in och tryck sedan på tangenterna i ordning',
    'Wait time between the keys. 1000 ms = 1 second.': 'Väntetid mellan tangenterna. 1000 ms = 1 sekund.',
    'Click, then press the key to repeat': 'Klicka och tryck sedan på tangenten som ska upprepas',
    'How fast the key repeats while you hold the button': 'Hur snabbt tangenten upprepas medan du håller knappen',
    'A command or script that runs when you press the button': 'Ett kommando eller skript som körs när du trycker på knappen',
    'Choose which profile to edit': 'Välj vilken profil du vill ändra',
    'Click, then press the mouse button to use as Hypershift': 'Klicka och tryck sedan på musknappen som ska vara Hypershift',
    'What the buttons do normally': 'Vad knapparna gör i vanliga fall',
    'What the buttons do while you hold the Hypershift button': 'Vad knapparna gör medan du håller Hypershift-knappen',
    "How this window looks. Follow the device: dark when the rest of your computer is dark": "Hur fönstret ser ut. Följ enheten: mörkt när resten av datorn är mörk",
    'A short message when you open a program that has its own profile': 'Ett kort meddelande när du öppnar ett program som har en egen profil',
    'Used as the starting value for new bindings': 'Används som startvärde för nya funktioner',
    'The background part that makes your mouse buttons work': 'Delen i bakgrunden som får musknapparna att fungera',
    'Click to choose what this button does': 'Klicka för att välja vad knappen gör',
    'Tick the programs this profile is for': 'Bocka i programmen som profilen gäller',
    'Help make Hypermouse better': 'Hjälp till att göra Hypermouse bättre',
    'Send feedback': 'Lämna feedback',
    "Tell us what's missing or what didn't work": 'Berätta vad som saknas eller inte fungerade',
    'Donate': 'Donera',
    'Hypermouse is free – a small gift keeps it going': 'Hypermouse är gratis – en liten gåva hjälper appen att leva vidare',
    'Quit': 'Avsluta',
    'Open': 'Öppna',
    'Hypermouse {} is available': 'Hypermouse {} finns',
    'Update': 'Uppdatera',
    'Downloads and installs the new version. Your profiles are kept.': 'Laddar ner och installerar den nya versionen. Dina profiler finns kvar.',
    'Hypermouse {} is available – update it with your package manager': 'Hypermouse {} finns – uppdatera via din pakethanterare',
    'Updating Hypermouse…': 'Uppdaterar Hypermouse…',
    'Downloading…': 'Laddar ner…',
    'Installing… (type your password)': 'Installerar… (skriv ditt lösenord)',
    'Update failed': 'Uppdateringen misslyckades',
    'Close': 'Stäng',
    'Nothing was changed. Try again later or use the one-line installer.': 'Inget ändrades. Försök igen senare eller använd installationsraden.',
    'Version {}': 'Version {}',
    'Up to date': 'Senaste versionen',
    'Check for updates': 'Sök efter uppdateringar',
    'Checking…': 'Söker…',
    'Asks GitHub right now if there is a newer Hypermouse': 'Frågar GitHub direkt om det finns en nyare Hypermouse',
    'Some buttons of your mouse are blocked (side keypad).': 'Vissa knappar på din mus är blockerade (sidoknappsatsen).',
    'Allow': 'Tillåt',
    'Lets Hypermouse read the side keypad of MMO mice (adds you to the input group). Asks for your password.': 'Låter Hypermouse läsa sidoknapparna på MMO-möss (lägger till dig i gruppen input). Frågar efter ditt lösenord.',
    'Done – log out and in again to use the side keypad.': 'Klart – logga ut och in igen för att använda sidoknapparna.',
    "Hypermouse can't see which program is in front – GNOME needs the small xremap extension.": 'Hypermouse ser inte vilket program som är framme – GNOME behöver det lilla xremap-tillägget.',
    'Install': 'Installera',
    'Installs the xremap GNOME extension from extensions.gnome.org.': 'Installerar xremap-tillägget för GNOME från extensions.gnome.org.',
    'Done – log out and in again so GNOME loads the extension.': 'Klart – logga ut och in igen så att GNOME laddar tillägget.',
    "That didn't work. Try again later.": 'Det gick inte. Försök igen senare.',
    'Welcome to Hypermouse': 'Välkommen till Hypermouse',
    'Press every button on your mouse once, and scroll – each one lights up and gets its own row.': 'Tryck på varje knapp på musen en gång, och scrolla – varje knapp lyser upp och får en egen rad.',
    "Click a button's binding to give it a new job: a key, a shortcut, a macro, turbo and more.": 'Klicka på en knapps funktion för att byta den mot en tangent, ett kortkommando, ett makro, turbo med mera.',
    'Want different buttons per game? Make a profile and add the game under Programs.': 'Vill du ha olika knappar i varje spel? Gör en profil och lägg till spelet under Program.',
    'Got it': 'Jag förstår',
    'Hides this guide. Your buttons stay as they are.': 'Döljer guiden. Dina knappar blir kvar som de är.',
    'Found {} buttons so far': '{} knappar hittade hittills',
    'No buttons found yet – press one!': 'Inga knappar hittade än. Tryck på en!',
    'Where your buttons are saved': 'Var dina knappar sparas',
    'In the app': 'I appen',
    'Different buttons per program, macros and scripts. Hypermouse does the work.': 'Olika knappar per program, makron och skript. Hypermouse sköter det.',
    'In the mouse (beta)': 'I musen (beta)',
    'One set of buttons that works on any computer, without Hypermouse.': 'En uppsättning knappar som fungerar på alla datorer, utan Hypermouse.',
    'Changes not saved in the mouse yet': 'Ändringar som inte är sparade i musen än',
    'Save to mouse': 'Spara i musen',
    "Saves this profile's buttons in the mouse": 'Sparar den här profilens knappar i musen',
    'The mouse has the buttons from {}': 'Musen har knapparna från {}',
    'Done': 'Klart',
    "It didn't work": 'Det gick inte',
    'Hypermouse may not talk to the mouse yet. Unplug it (or its receiver), plug it in again and retry.': 'Hypermouse får inte prata med musen än. Dra ur den (eller mottagaren), sätt i den igen och försök på nytt.',
    "None of this profile's buttons can be saved in the mouse. Give a button a key, shortcut, click or turbo first.": 'Ingen av profilens knappar kan sparas i musen. Ge först en knapp en tangent, ett kortkommando, klick eller turbo.',
    'Some buttons may have changed. Turn the mouse on and choose Put back.': 'Några knappar kan ha ändrats. Slå på musen och välj Lägg tillbaka.',
    'Your mouse works as before.': 'Musen fungerar som förut.',
    "Report it and we'll fix it: you see everything before it is sent.": 'Rapportera det så rättar vi felet. Du ser allt innan det skickas.',
    'Report a problem': 'Rapportera problem',
    'Put back': 'Lägg tillbaka',
    'No mouse with its own memory found': 'Hittade ingen mus med eget minne',
    'Save {} in your mouse?': 'Spara {} i musen?',
    'Hypermouse first keeps a copy of what is in the mouse, so you can always go back. Leave the mouse on while it saves.': 'Hypermouse sparar först en kopia av det som finns i musen, så att du alltid kan gå tillbaka. Låt musen vara på medan det sparas.',
    'Beta: not tested on every mouse yet.': 'Beta: inte testat på alla möss än.',
    'Choose which mouse to save in': 'Välj vilken mus det ska sparas i',
    '{} buttons are saved in the mouse.': '{} knappar är sparade i musen.',
    'These still need Hypermouse: {}': 'De här behöver fortfarande Hypermouse: {}',
    'Saving in the mouse…': 'Sparar i musen…',
    'Connect the mouse first, so it can be put back': 'Anslut musen först, så att den kan läggas tillbaka',
    'The mouse is as it was before, and your buttons are in the app again.': 'Musen är som den var innan, och dina knappar finns i appen igen.',
    'Putting the mouse back…': 'Lägger tillbaka musen…',
    'Choose one colour first (Static)': 'Välj en färg först (Fast)',
    'Saving the colour…': 'Sparar färgen…',
    'The colour is stored and stays after sleep and on other computers.': 'Färgen är sparad och finns kvar efter viloläge och på andra datorer.',
    'Keep this colour in the device (beta)': 'Spara färgen i enheten (beta)',
    "Stored in your Razer mouse and mat, so it doesn't turn into a rainbow after sleep": 'Sparas i din Razer-mus och musmatta, så att färgen inte blir regnbåge efter viloläge',
    "Stores the colour in the device's own memory": 'Sparar färgen i enhetens eget minne',
    'What is good, what is wrong, or what do you miss?': 'Vad är bra, vad är fel, eller vad saknar du?',
    'Email or Discord, if you want an answer (optional)': 'Mejl eller Discord, om du vill ha svar (frivilligt)',
    'Also sent: {}': 'Skickas med: {}',
    'Send': 'Skicka',
    'Thank you! Your feedback has been sent': 'Tack! Din feedback är skickad',
    "Couldn't send – check your internet connection": 'Kunde inte skicka – kontrollera internet',
    'Add click': 'Lägg till klick',
    'Adds a mouse click to the macro': 'Lägger till ett musklick i makrot',
    'Hold each press (ms)': 'Håll nere varje tryck (ms)',
    'How long each key or click is held down. 0 = a quick tap.': 'Hur länge varje tangent eller klick hålls nere. 0 = ett snabbt tryck.',
    'Repeat until I press again': 'Upprepa tills jag trycker igen',
    'One press starts it, the next press stops it': 'Ett tryck startar, nästa tryck stoppar',
    'Pause between rounds (ms)': 'Paus mellan varven (ms)',
    'Wait time before the macro starts over. 1000 ms = 1 second.': 'Väntetid innan makrot börjar om. 1000 ms = 1 sekund.',
    'Copy profile': 'Kopiera profilen',
}
KEYS = list(SV)  # the English texts, in the order used by the files in locale/
LOCALE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale")
# languages offered in the app: code -> own name
NAMES = {"en": "English", "sv": "Svenska", "de": "Deutsch", "es": "Español", "fr": "Français", "it": "Italiano",
         "pt_BR": "Português (Brasil)", "pl": "Polski", "ru": "Русский"}
LANGS = {"sv": SV}
_lang = None


def _load(code):
    """locale/<code>.txt: one translation per line, same order as KEYS."""
    if code in LANGS:
        return LANGS[code]
    try:
        with open(os.path.join(LOCALE, code + ".txt"), encoding="utf-8") as f:
            lines = f.read().split("\n")
    except OSError:
        return None
    d = {}
    for en, tr in zip(KEYS, lines):
        if not tr.strip():
            continue
        if en.endswith(" ") and not tr.endswith(" "):
            tr += " "
        if en.startswith(" ") and not tr.startswith(" "):
            tr = " " + tr
        d[en] = tr
    LANGS[code] = d
    return d


def available():
    """[(code, name)] – English first, then every language that has a file."""
    out = [("en", "English"), ("sv", "Svenska")]
    try:
        for f in sorted(os.listdir(LOCALE)):
            code = f[:-4]
            if f.endswith(".txt") and code not in ("en", "sv"):
                out.append((code, NAMES.get(code, code)))
    except OSError:
        pass
    return out


def set_language(code):
    """code: "system", "en", "sv", "pt_BR" …"""
    global _lang
    if not code or code == "system":
        env = os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
        loc = env.split(":")[0].split(".")[0]
        code = loc if _load(loc) else loc.split("_")[0].lower()
        if code == "pt":
            code = "pt_BR"
    _lang = None if code == "en" else _load(code)


def _(text):
    return _lang.get(text, text) if _lang else text
