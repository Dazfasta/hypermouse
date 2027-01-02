#!/usr/bin/env python3
"""Generates windows/Strings.cs from the Linux translations (src/hm_i18n.py, src/locale/*.txt)
plus the Windows-only texts below. Run from the repository root: python3 windows/tools/gen_strings.py"""
import os, sys
sys.path.insert(0, "src")
import hm_i18n as i

L = ["sv", "de", "es", "fr", "pl", "pt_BR", "ru"]
WIN = {
 "Install this first: {} needs a free add-on for its side buttons": ["Installera detta först: {} behöver ett gratis tillägg för sidoknapparna", "Zuerst installieren: {} braucht für die Seitentasten ein kostenloses Add-on", "Instala esto primero: {} necesita un complemento gratuito para sus botones laterales", "À installer d'abord : {} a besoin d'un module gratuit pour ses boutons latéraux", "Najpierw zainstaluj: {} wymaga darmowego dodatku do przycisków bocznych", "Instale isto primeiro: {} precisa de um complemento gratuito para os botões laterais", "Сначала установите: для боковых кнопок {} нужно бесплатное дополнение"],
 "Hypermouse installs it for you. Windows asks for permission, then you restart the computer once.": ["Hypermouse installerar det åt dig. Windows frågar om lov, sedan startar du om datorn en gång.", "Hypermouse installiert es für dich. Windows fragt nach Erlaubnis, danach startest du den Computer einmal neu.", "Hypermouse lo instala por ti. Windows pide permiso y luego reinicias el equipo una vez.", "Hypermouse l'installe pour vous. Windows demande l'autorisation, puis vous redémarrez l'ordinateur une fois.", "Hypermouse zainstaluje go za Ciebie. Windows poprosi o zgodę, potem raz uruchom komputer ponownie.", "O Hypermouse instala para você. O Windows pede permissão e depois você reinicia o computador uma vez.", "Hypermouse установит его за вас. Windows запросит разрешение, затем один раз перезагрузите компьютер."],
 "Does your mouse have many buttons on the side, like 12?": ["Har din mus många knappar på sidan, till exempel 12?", "Hat deine Maus viele Tasten an der Seite, zum Beispiel 12?", "¿Tu ratón tiene muchos botones laterales, por ejemplo 12?", "Votre souris a-t-elle beaucoup de boutons sur le côté, par exemple 12 ?", "Czy Twoja mysz ma dużo przycisków z boku, na przykład 12?", "Seu mouse tem muitos botões na lateral, por exemplo 12?", "У вашей мыши много боковых кнопок, например 12?"],
 "Then install the free add-on first, or the side buttons won't work. Other mice don't need it.": ["Installera då det fria tillägget först, annars fungerar inte sidoknapparna. Andra möss behöver det inte.", "Dann installiere zuerst das kostenlose Add-on, sonst funktionieren die Seitentasten nicht. Andere Mäuse brauchen es nicht.", "Entonces instala primero el complemento gratuito o los botones laterales no funcionarán. Otros ratones no lo necesitan.", "Installez alors d'abord le module gratuit, sinon les boutons latéraux ne fonctionneront pas. Les autres souris n'en ont pas besoin.", "Najpierw zainstaluj darmowy dodatek, inaczej przyciski boczne nie będą działać. Inne myszy go nie potrzebują.", "Então instale primeiro o complemento gratuito, ou os botões laterais não vão funcionar. Outros mouses não precisam dele.", "Тогда сначала установите бесплатное дополнение, иначе боковые кнопки не будут работать. Другим мышам оно не нужно."],
 "After that the side buttons work.": ["Sedan fungerar sidoknapparna.", "Danach funktionieren die Seitentasten.", "Después funcionarán los botones laterales.", "Ensuite, les boutons latéraux fonctionneront.", "Potem przyciski boczne będą działać.", "Depois disso, os botões laterais funcionam.", "После этого боковые кнопки заработают."],
 "Restart…": ["Starta om…", "Neu starten…", "Reiniciar…", "Redémarrer…", "Uruchom ponownie…", "Reiniciar…", "Перезагрузить…"],
 "Not needed": ["Behövs inte", "Nicht nötig", "No hace falta", "Pas nécessaire", "Niepotrzebne", "Não precisa", "Не нужно"],
 "Hides this. You can still install it under Settings → Mice.": ["Döljer rutan. Du kan ändå installera det under Inställningar → Möss.", "Blendet dies aus. Du kannst es weiterhin unter Einstellungen → Mäuse installieren.", "Oculta esto. Aún puedes instalarlo en Ajustes → Ratones.", "Masque ceci. Vous pouvez toujours l'installer sous Paramètres → Souris.", "Ukrywa to. Nadal możesz zainstalować go w Ustawienia → Myszy.", "Oculta isto. Você ainda pode instalá-lo em Configurações → Mouses.", "Скрывает это. Установить можно и позже: Настройки → Мыши."],
 'Colours from the wallpaper': ["Färger från bakgrundsbilden", "Farben aus dem Hintergrundbild", "Colores del fondo de pantalla", "Couleurs du fond d'écran", "Kolory z tapety", "Cores do papel de parede", "Цвета из обоев"],
 'The window and its buttons take the colours of your wallpaper': ["Fönstret och knapparna får samma färger som din bakgrund", "Das Fenster und die Tasten nehmen die Farben deines Hintergrunds an", "La ventana y sus botones toman los colores de tu fondo", "La fenêtre et ses boutons prennent les couleurs de votre fond d'écran", "Okno i przyciski przyjmują kolory tapety", "A janela e os botões usam as cores do seu papel de parede", "Окно и кнопки принимают цвета ваших обоев"],
 "DPI up button": ["DPI upp-knapp", "DPI-hoch-Taste", "Botón subir DPI", "Bouton DPI +", "Przycisk DPI w górę", "Botão aumentar DPI", "Кнопка DPI вверх"],
 "DPI down button": ["DPI ner-knapp", "DPI-runter-Taste", "Botón bajar DPI", "Bouton DPI −", "Przycisk DPI w dół", "Botão diminuir DPI", "Кнопка DPI вниз"],
 "DPI button": ["DPI-knapp", "DPI-Taste", "Botón DPI", "Bouton DPI", "Przycisk DPI", "Botão DPI", "Кнопка DPI"],
 "Profile button": ["Profilknapp", "Profiltaste", "Botón de perfil", "Bouton de profil", "Przycisk profilu", "Botão de perfil", "Кнопка профиля"],
 "Sensitivity button (thumb)": ["Känslighetsknapp (tummen)", "Empfindlichkeitstaste (Daumen)", "Botón de sensibilidad (pulgar)", "Bouton de sensibilité (pouce)", "Przycisk czułości (kciuk)", "Botão de sensibilidade (polegar)", "Кнопка чувствительности (большой палец)"],
 "Scroll mode button": ["Hjullägesknapp", "Radmodus-Taste", "Botón de modo de rueda", "Bouton de mode molette", "Przycisk trybu kółka", "Botão do modo da roda", "Кнопка режима колеса"],
 "Exit": ["Avsluta", "Beenden", "Salir", "Quitter", "Zakończ", "Sair", "Выход"],
 "Hypermouse keeps running in the tray.": ["Hypermouse fortsätter köra i systemfältet.", "Hypermouse läuft im Infobereich weiter.",
   "Hypermouse sigue funcionando en la bandeja.", "Hypermouse continue dans la zone de notification.",
   "Hypermouse działa dalej w zasobniku.", "O Hypermouse continua rodando na bandeja.", "Hypermouse продолжает работать в трее."],
 "Programs (.exe)": ["Program (.exe)", "Programme (.exe)", "Programas (.exe)", "Programmes (.exe)", "Programy (.exe)", "Programas (.exe)", "Программы (.exe)"],
 "Browse…": ["Bläddra…", "Durchsuchen…", "Examinar…", "Parcourir…", "Przeglądaj…", "Procurar…", "Обзор…"],
 "Type the program's file name, e.g. game.exe": ["Skriv programmets filnamn, t.ex. spel.exe", "Dateiname des Programms, z. B. spiel.exe",
   "Escribe el nombre del archivo, p. ej. juego.exe", "Nom du fichier du programme, p. ex. jeu.exe", "Nazwa pliku programu, np. gra.exe",
   "Nome do arquivo do programa, ex. jogo.exe", "Имя файла программы, напр. game.exe"],
 "Side buttons 1–12 (MMO mice) need the free Interception driver on Windows.": [
   "Sidoknapp 1–12 (MMO-möss) kräver den fria drivrutinen Interception på Windows.",
   "Seitentasten 1–12 (MMO-Mäuse) brauchen unter Windows den freien Interception-Treiber.",
   "Los botones laterales 1–12 (ratones MMO) necesitan el driver gratuito Interception en Windows.",
   "Les boutons latéraux 1–12 (souris MMO) nécessitent le pilote gratuit Interception sous Windows.",
   "Przyciski boczne 1–12 (myszy MMO) wymagają w Windows darmowego sterownika Interception.",
   "Os botões laterais 1–12 (mouses MMO) precisam do driver gratuito Interception no Windows.",
   "Боковым кнопкам 1–12 (MMO-мыши) в Windows нужен бесплатный драйвер Interception."],
 "See Settings → Mice.": ["Se Inställningar → Möss.", "Siehe Einstellungen → Mäuse.", "Ver Ajustes → Ratones.", "Voir Paramètres → Souris.",
   "Zobacz Ustawienia → Myszy.", "Veja Configurações → Mouses.", "См. Настройки → Мыши."],
 "Switch on your mouse's side keypad under Settings → Mice.": ["Slå på musens sidoknappar under Inställningar → Möss.",
   "Schalte das Seitentastenfeld deiner Maus unter Einstellungen → Mäuse ein.", "Activa el teclado lateral de tu ratón en Ajustes → Ratones.",
   "Activez le pavé latéral de votre souris dans Paramètres → Souris.", "Włącz boczną klawiaturę myszy w Ustawienia → Myszy.",
   "Ative o teclado lateral do mouse em Configurações → Mouses.", "Включите боковую клавиатуру мыши в Настройки → Мыши."],
 "Normal mouse buttons work on every mouse. For side buttons 1–12, switch on your mouse's side keypad here. Press a side button to make it show up.": [
   "Vanliga musknappar fungerar på alla möss. För sidoknapp 1–12 slår du på musens sidoknappar här. Tryck på en sidoknapp så dyker den upp.",
   "Normale Maustasten funktionieren mit jeder Maus. Für die Seitentasten 1–12 schalte hier das Tastenfeld deiner Maus ein. Drücke eine Seitentaste, damit es erscheint.",
   "Los botones normales funcionan con cualquier ratón. Para los laterales 1–12, activa aquí el teclado lateral. Pulsa un botón lateral para que aparezca.",
   "Les boutons normaux fonctionnent avec toute souris. Pour les boutons 1–12, activez ici le pavé latéral. Appuyez sur un bouton latéral pour le voir apparaître.",
   "Zwykłe przyciski działają z każdą myszą. Dla przycisków 1–12 włącz tu boczną klawiaturę myszy. Naciśnij boczny przycisk, aby się pojawiła.",
   "Os botões normais funcionam em qualquer mouse. Para os laterais 1–12, ative aqui o teclado lateral. Aperte um botão lateral para ele aparecer.",
   "Обычные кнопки работают с любой мышью. Для кнопок 1–12 включите здесь боковую клавиатуру мыши. Нажмите боковую кнопку, чтобы она появилась."],
 "Normal mouse buttons, the wheel and back/forward work on every mouse without anything extra.": [
   "Vanliga musknappar, hjulet och bakåt/framåt fungerar på alla möss utan något extra.",
   "Normale Maustasten, das Rad und Zurück/Vor funktionieren mit jeder Maus ohne Extras.",
   "Los botones normales, la rueda y atrás/adelante funcionan con cualquier ratón sin nada extra.",
   "Les boutons normaux, la molette et précédent/suivant fonctionnent avec toute souris sans rien d'autre.",
   "Zwykłe przyciski, kółko oraz wstecz/dalej działają z każdą myszą bez dodatków.",
   "Os botões normais, a roda e voltar/avançar funcionam em qualquer mouse sem nada extra.",
   "Обычные кнопки, колесо и назад/вперёд работают с любой мышью без дополнительных программ."],
 "Hypermouse can install it for you (needs administrator rights and a restart).": [
   "Hypermouse kan installera den åt dig (kräver administratörsrättigheter och omstart).",
   "Hypermouse kann ihn für dich installieren (Administratorrechte und Neustart nötig).",
   "Hypermouse puede instalarlo por ti (requiere permisos de administrador y reiniciar).",
   "Hypermouse peut l'installer pour vous (droits administrateur et redémarrage nécessaires).",
   "Hypermouse może go zainstalować (wymaga uprawnień administratora i restartu).",
   "O Hypermouse pode instalá-lo para você (requer administrador e reinicialização).",
   "Hypermouse может установить его (нужны права администратора и перезагрузка)."],
 "Install…": ["Installera…", "Installieren…", "Instalar…", "Installer…", "Zainstaluj…", "Instalar…", "Установить…"],
 "Restart Windows to finish the installation": ["Starta om Windows för att slutföra installationen", "Starte Windows neu, um die Installation abzuschließen",
   "Reinicia Windows para terminar la instalación", "Redémarrez Windows pour terminer l'installation", "Uruchom ponownie Windows, aby dokończyć instalację",
   "Reinicie o Windows para concluir a instalação", "Перезагрузите Windows, чтобы завершить установку"],
 "Not installed": ["Inte installerad", "Nicht installiert", "No instalado", "Non installé", "Nie zainstalowano", "Não instalado", "Не установлен"],
 "Hypermouse will download the free Interception driver from its official page (github.com/oblitum/Interception) and install it. Windows asks for administrator rights. Restart Windows afterwards.": [
   "Hypermouse laddar ner den fria drivrutinen Interception från dess officiella sida (github.com/oblitum/Interception) och installerar den. Windows frågar efter administratörsrättigheter. Starta om Windows efteråt.",
   "Hypermouse lädt den freien Interception-Treiber von seiner offiziellen Seite (github.com/oblitum/Interception) herunter und installiert ihn. Windows fragt nach Administratorrechten. Danach Windows neu starten.",
   "Hypermouse descargará el driver gratuito Interception de su página oficial (github.com/oblitum/Interception) y lo instalará. Windows pedirá permisos de administrador. Reinicia Windows después.",
   "Hypermouse va télécharger le pilote gratuit Interception depuis sa page officielle (github.com/oblitum/Interception) et l'installer. Windows demande les droits administrateur. Redémarrez Windows ensuite.",
   "Hypermouse pobierze darmowy sterownik Interception z jego oficjalnej strony (github.com/oblitum/Interception) i go zainstaluje. Windows poprosi o uprawnienia administratora. Potem uruchom Windows ponownie.",
   "O Hypermouse vai baixar o driver gratuito Interception da página oficial (github.com/oblitum/Interception) e instalá-lo. O Windows pedirá permissão de administrador. Reinicie o Windows depois.",
   "Hypermouse скачает бесплатный драйвер Interception с официальной страницы (github.com/oblitum/Interception) и установит его. Windows запросит права администратора. Затем перезагрузите Windows."],
 "Continue?": ["Fortsätta?", "Fortfahren?", "¿Continuar?", "Continuer ?", "Kontynuować?", "Continuar?", "Продолжить?"],
 "Downloading…": ["Laddar ner…", "Lädt herunter…", "Descargando…", "Téléchargement…", "Pobieranie…", "Baixando…", "Загрузка…"],
 "Could not install: {}": ["Kunde inte installera: {}", "Installation fehlgeschlagen: {}", "No se pudo instalar: {}", "Installation impossible : {}",
   "Nie udało się zainstalować: {}", "Não foi possível instalar: {}", "Не удалось установить: {}"],
 "Done. Restart Windows now to switch on the side buttons?": ["Klart. Starta om Windows nu för att slå på sidoknapparna?",
   "Fertig. Windows jetzt neu starten, um die Seitentasten einzuschalten?", "Listo. ¿Reiniciar Windows ahora para activar los botones laterales?",
   "Terminé. Redémarrer Windows maintenant pour activer les boutons latéraux ?", "Gotowe. Uruchomić ponownie Windows teraz, aby włączyć przyciski boczne?",
   "Pronto. Reiniciar o Windows agora para ativar os botões laterais?", "Готово. Перезагрузить Windows сейчас, чтобы включить боковые кнопки?"],
 "Hypershift, tap/hold, macros, turbo, scripts and more": ["Hypershift, kort/långt tryck, makron, turbo, skript med mera",
   "Hypershift, Tippen/Halten, Makros, Turbo, Skripte und mehr", "Hypershift, toque/mantener, macros, turbo, scripts y más",
   "Hypershift, appui court/long, macros, turbo, scripts et plus", "Hypershift, krótkie/długie naciśnięcie, makra, turbo, skrypty i więcej",
   "Hypershift, toque/segurar, macros, turbo, scripts e mais", "Hypershift, короткое/долгое нажатие, макросы, турбо, скрипты и другое"],
 "Keeps the last 10 versions of your profiles. Restore with Import in the ☰ menu.": [
   "Sparar de 10 senaste versionerna av dina profiler. Återställ med Importera i ☰-menyn.",
   "Behält die letzten 10 Versionen deiner Profile. Wiederherstellen über Importieren im ☰-Menü.",
   "Guarda las 10 últimas versiones de tus perfiles. Restaura con Importar en el menú ☰.",
   "Garde les 10 dernières versions de vos profils. Restaurez avec Importer dans le menu ☰.",
   "Przechowuje 10 ostatnich wersji profili. Przywróć przez Importuj w menu ☰.",
   "Guarda as 10 últimas versões dos seus perfis. Restaure com Importar no menu ☰.",
   "Хранит 10 последних версий профилей. Восстановить: Импорт в меню ☰."],
 "Runs a command or a script file when you press the button (with cmd, as you).": [
   "Kör ett kommando eller en skriptfil när du trycker på knappen (med cmd, som du).",
   "Führt beim Drücken einen Befehl oder eine Skriptdatei aus (mit cmd, als du).",
   "Ejecuta un comando o un script al pulsar el botón (con cmd, como tú).",
   "Lance une commande ou un script quand vous appuyez sur le bouton (avec cmd, en votre nom).",
   "Uruchamia polecenie lub skrypt po naciśnięciu przycisku (przez cmd, jako ty).",
   "Executa um comando ou script ao apertar o botão (com cmd, como você).",
   "Запускает команду или скрипт при нажатии кнопки (через cmd, от вашего имени)."],
 "Nothing was changed. The download page opens so you can get the new version by hand.": [
   "Inget ändrades. Nedladdningssidan öppnas så att du kan hämta den nya versionen själv.",
   "Es wurde nichts geändert. Die Download-Seite öffnet sich, damit du die neue Version selbst holen kannst.",
   "No se cambió nada. Se abre la página de descarga para que obtengas la nueva versión a mano.",
   "Rien n'a été modifié. La page de téléchargement s'ouvre pour récupérer la nouvelle version vous-même.",
   "Nic nie zostało zmienione. Otworzy się strona pobierania, aby pobrać nową wersję ręcznie.",
   "Nada foi alterado. A página de download abre para você baixar a nova versão manualmente.",
   "Ничего не изменено. Откроется страница загрузки, чтобы скачать новую версию вручную."],
 "Hypermouse restarts by itself when it is done.": ["Hypermouse startar om av sig själv när den är klar.",
   "Hypermouse startet danach von selbst neu.", "Hypermouse se reinicia solo al terminar.", "Hypermouse redémarre tout seul une fois terminé.",
   "Hypermouse uruchomi się ponownie sam po zakończeniu.", "O Hypermouse reinicia sozinho ao terminar.", "Hypermouse перезапустится сам по окончании."],
 "No profiles yet. Create one for your game or program.": ["Inga profiler än. Skapa en för ditt spel eller program.",
   "Noch keine Profile. Erstelle eins für dein Spiel oder Programm.", "Aún no hay perfiles. Crea uno para tu juego o programa.",
   "Aucun profil pour l'instant. Créez-en un pour votre jeu ou programme.", "Brak profili. Utwórz profil dla swojej gry lub programu.",
   "Nenhum perfil ainda. Crie um para seu jogo ou programa.", "Профилей пока нет. Создайте профиль для игры или программы."],
}

MAC = {
 "{} needs one more permission for its side buttons": ["{} behöver en tillåtelse till för sidoknapparna", "{} braucht für die Seitentasten noch eine Berechtigung", "{} necesita un permiso más para sus botones laterales", "{} a besoin d'une autorisation de plus pour ses boutons latéraux", "{} wymaga jeszcze jednego uprawnienia do przycisków bocznych", "{} precisa de mais uma permissão para os botões laterais", "Для боковых кнопок {} нужно ещё одно разрешение"],
 "Open System Settings → Privacy & Security → Input Monitoring and switch on Hypermouse. Then quit Hypermouse and open it again.": ["Öppna Systeminställningar → Integritet och säkerhet → Tangentbordsövervakning och slå på Hypermouse. Avsluta sedan Hypermouse och öppna det igen.", "Öffne Systemeinstellungen → Datenschutz & Sicherheit → Eingabeüberwachung und schalte Hypermouse ein. Beende dann Hypermouse und öffne es wieder.", "Abre Ajustes del Sistema → Privacidad y seguridad → Monitorización de entrada y activa Hypermouse. Después cierra Hypermouse y vuelve a abrirlo.", "Ouvrez Réglages Système → Confidentialité et sécurité → Surveillance de l'entrée et activez Hypermouse. Quittez ensuite Hypermouse et rouvrez-le.", "Otwórz Ustawienia systemowe → Prywatność i ochrona → Monitorowanie wprowadzania i włącz Hypermouse. Potem zamknij Hypermouse i otwórz go ponownie.", "Abra Ajustes do Sistema → Privacidade e Segurança → Monitoramento de Entrada e ative o Hypermouse. Depois encerre o Hypermouse e abra-o de novo.", "Откройте Системные настройки → Конфиденциальность и безопасность → Мониторинг ввода и включите Hypermouse. Затем закройте Hypermouse и откройте снова."],
 "Hypermouse needs permission to see your mouse buttons.": ["Hypermouse behöver tillåtelse att se dina musknappar.",
   "Hypermouse braucht die Erlaubnis, deine Maustasten zu sehen.", "Hypermouse necesita permiso para ver los botones del ratón.",
   "Hypermouse a besoin d'une autorisation pour voir les boutons de la souris.", "Hypermouse potrzebuje uprawnień, aby widzieć przyciski myszy.",
   "O Hypermouse precisa de permissão para ver os botões do mouse.", "Hypermouse нужно разрешение, чтобы видеть кнопки мыши."],
 "Open System Settings → Privacy & Security → Accessibility and switch on Hypermouse.": [
   "Öppna Systeminställningar → Integritet och säkerhet → Hjälpmedel och slå på Hypermouse.",
   "Öffne Systemeinstellungen → Datenschutz & Sicherheit → Bedienungshilfen und schalte Hypermouse ein.",
   "Abre Ajustes del Sistema → Privacidad y seguridad → Accesibilidad y activa Hypermouse.",
   "Ouvrez Réglages Système → Confidentialité et sécurité → Accessibilité et activez Hypermouse.",
   "Otwórz Ustawienia systemowe → Prywatność i ochrona → Dostępność i włącz Hypermouse.",
   "Abra Ajustes do Sistema → Privacidade e Segurança → Acessibilidade e ative o Hypermouse.",
   "Откройте Системные настройки → Конфиденциальность и безопасность → Универсальный доступ и включите Hypermouse."],
 "Open System Settings": ["Öppna Systeminställningar", "Systemeinstellungen öffnen", "Abrir Ajustes del Sistema", "Ouvrir Réglages Système",
   "Otwórz Ustawienia systemowe", "Abrir Ajustes do Sistema", "Открыть Системные настройки"],
 "Permissions": ["Behörigheter", "Berechtigungen", "Permisos", "Autorisations", "Uprawnienia", "Permissões", "Разрешения"],
 "Accessibility": ["Hjälpmedel", "Bedienungshilfen", "Accesibilidad", "Accessibilité", "Dostępność", "Acessibilidade", "Универсальный доступ"],
 "Needed for all mouse buttons": ["Krävs för alla musknappar", "Nötig für alle Maustasten", "Necesario para todos los botones",
   "Nécessaire pour tous les boutons", "Wymagane dla wszystkich przycisków", "Necessário para todos os botões", "Нужно для всех кнопок мыши"],
 "Input Monitoring": ["Tangentbordsövervakning", "Eingabeüberwachung", "Monitorización de entrada", "Surveillance de l'entrée",
   "Monitorowanie wprowadzania", "Monitoramento de Entrada", "Мониторинг ввода"],
 "Needed for buttons your mouse sends as keys": ["Krävs för knappar som musen skickar som tangenter", "Nötig für Tasten, die die Maus als Tastatur-Tasten sendet",
   "Necesario para botones que el ratón envía como teclas", "Nécessaire pour les boutons envoyés comme des touches",
   "Wymagane dla przycisków wysyłanych jako klawisze", "Necessário para botões que o mouse envia como teclas", "Нужно для кнопок, которые мышь отправляет как клавиши"],
 "Allowed": ["Tillåten", "Erlaubt", "Permitido", "Autorisé", "Dozwolone", "Permitido", "Разрешено"],
 "Allow…": ["Tillåt…", "Erlauben…", "Permitir…", "Autoriser…", "Zezwól…", "Permitir…", "Разрешить…"],
 "Runs a command or a script file when you press the button (with zsh, as you).": [
   "Kör ett kommando eller en skriptfil när du trycker på knappen (med zsh, som du).",
   "Führt beim Drücken einen Befehl oder eine Skriptdatei aus (mit zsh, als du).",
   "Ejecuta un comando o un script al pulsar el botón (con zsh, como tú).",
   "Lance une commande ou un script quand vous appuyez sur le bouton (avec zsh, en votre nom).",
   "Uruchamia polecenie lub skrypt po naciśnięciu przycisku (przez zsh, jako ty).",
   "Executa um comando ou script ao apertar o botão (com zsh, como você).",
   "Запускает команду или скрипт при нажатии кнопки (через zsh, от вашего имени)."],
 "Type the app's name, e.g. Safari": ["Skriv appens namn, t.ex. Safari", "Name der App, z. B. Safari", "Escribe el nombre de la app, p. ej. Safari",
   "Nom de l'app, p. ex. Safari", "Nazwa aplikacji, np. Safari", "Nome do app, ex. Safari", "Имя приложения, напр. Safari"],
 "Quit Hypermouse": ["Avsluta Hypermouse", "Hypermouse beenden", "Salir de Hypermouse", "Quitter Hypermouse", "Zakończ Hypermouse",
   "Sair do Hypermouse", "Выйти из Hypermouse"],
}

WIN_IT = {
    "Install this first: {} needs a free add-on for its side buttons": "Installa prima questo: {} richiede un componente gratuito per i pulsanti laterali",
    "Hypermouse installs it for you. Windows asks for permission, then you restart the computer once.": "Hypermouse lo installa per te. Windows chiede il permesso, poi riavvii il computer una volta.",
    "Does your mouse have many buttons on the side, like 12?": "Il tuo mouse ha molti pulsanti laterali, per esempio 12?",
    "Then install the free add-on first, or the side buttons won't work. Other mice don't need it.": "Allora installa prima il componente gratuito, altrimenti i pulsanti laterali non funzioneranno. Gli altri mouse non ne hanno bisogno.",
    "After that the side buttons work.": "Dopo, i pulsanti laterali funzioneranno.",
    "Restart…": "Riavvia…",
    "Not needed": "Non serve",
    "Hides this. You can still install it under Settings → Mice.": "Nasconde questo avviso. Puoi comunque installarlo da Impostazioni → Mouse.",
    "Colours from the wallpaper": "Colori dallo sfondo",
    "The window and its buttons take the colours of your wallpaper": "La finestra e i pulsanti prendono i colori del tuo sfondo",
    "DPI up button": "Pulsante DPI su",
    "DPI down button": "Pulsante DPI giù",
    "DPI button": "Pulsante DPI",
    "Profile button": "Pulsante profilo",
    "Sensitivity button (thumb)": "Pulsante sensibilità (pollice)",
    "Scroll mode button": "Pulsante modalità rotella",
    "unexpected end": "fine del file imprevista",
    "expected :": "atteso :",
    "expected , or }": "attesa una virgola o }",
    "expected , or ]": "attesa una virgola o ]",
    "expected string": "attesa una stringa",
    "bad value at {}": "valore non valido alla posizione {}",
    "exit {}": "codice di uscita {}",
    "Exit": "Esci",
    "Hypermouse keeps running in the tray.": "Hypermouse rimane attivo nell’area di notifica.",
    "Programs (.exe)": "Programmi (.exe)",
    "Browse…": "Sfoglia…",
    "Type the program's file name, e.g. game.exe": "Inserisci il nome del file del programma, ad esempio game.exe",
    "Side buttons 1–12 (MMO mice) need the free Interception driver on Windows.": "Su Windows i pulsanti laterali 1–12 dei mouse MMO richiedono il driver gratuito Interception.",
    "See Settings → Mice.": "Vedi Impostazioni → Mouse.",
    "Switch on your mouse's side keypad under Settings → Mice.": "Abilita il tastierino laterale del mouse in Impostazioni → Mouse.",
    "Normal mouse buttons work on every mouse. For side buttons 1–12, switch on your mouse's side keypad here. Press a side button to make it show up.": "I pulsanti standard funzionano su tutti i mouse. Per usare i pulsanti laterali 1–12, abilita qui il tastierino del mouse. Premi un pulsante laterale per rilevarlo.",
    "Normal mouse buttons, the wheel and back/forward work on every mouse without anything extra.": "I pulsanti standard, la rotellina e i pulsanti Indietro e Avanti funzionano senza software aggiuntivo.",
    "Hypermouse can install it for you (needs administrator rights and a restart).": "Hypermouse può installarlo. Servono i permessi di amministratore e un riavvio.",
    "Install…": "Installa…",
    "Restart Windows to finish the installation": "Riavvia Windows per completare l’installazione",
    "Not installed": "Non installato",
    "Hypermouse will download the free Interception driver from its official page (github.com/oblitum/Interception) and install it. Windows asks for administrator rights. Restart Windows afterwards.": "Hypermouse scaricherà il driver gratuito Interception dalla pagina ufficiale (github.com/oblitum/Interception) e lo installerà. Windows richiederà i permessi di amministratore. Al termine riavvia Windows.",
    "Continue?": "Continuare?",
    "Downloading…": "Download in corso…",
    "Could not install: {}": "Impossibile installare: {}",
    "Done. Restart Windows now to switch on the side buttons?": "Installazione completata. Riavviare Windows per abilitare i pulsanti laterali?",
    "Hypershift, tap/hold, macros, turbo, scripts and more": "Hypershift, pressione breve o prolungata, macro, turbo, script e altro",
    "Keeps the last 10 versions of your profiles. Restore with Import in the ☰ menu.": "Conserva le ultime 10 versioni dei profili. Per ripristinarle, scegli Importa nel menu ☰.",
    "Runs a command or a script file when you press the button (with cmd, as you).": "Esegue un comando o uno script tramite cmd con i tuoi permessi quando premi il pulsante.",
    "Nothing was changed. The download page opens so you can get the new version by hand.": "Nessuna modifica effettuata. Si aprirà la pagina da cui scaricare manualmente la nuova versione.",
    "Hypermouse restarts by itself when it is done.": "Al termine Hypermouse si riavvierà automaticamente.",
    "No profiles yet. Create one for your game or program.": "Nessun profilo. Creane uno per il tuo gioco o programma.",
    "Automatic (system language)": "Automatica (lingua di sistema)",
    "not a Hypermouse file": "il file non è un profilo Hypermouse",
    "Hypermouse.exe is missing in the download": "il download non contiene Hypermouse.exe"
}

def esc(t): return t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
keys = i.KEYS
langs = {"sv": [i.SV.get(k, "") for k in keys]}
for f in sorted(os.listdir("src/locale")):
    d = i._load(f[:-4]); langs[f[:-4]] = [d.get(k, "") for k in keys]
out = ["// Generated by windows/tools/gen_strings.py from the Linux translations – do not edit by hand.",
       "using System.Collections.Generic;", "static class Strings {", "  public static readonly string[] Keys = {"]
out += ['    "%s",' % esc(k) for k in keys] + ["  };"]
out.append("  public static readonly Dictionary<string, Dictionary<string, string>> Win = new Dictionary<string, Dictionary<string, string>> {")
for k in dict.fromkeys([*WIN, *WIN_IT]):
    vals = list(zip(L, WIN.get(k, [])))
    if k in WIN_IT:
        vals.append(("it", WIN_IT[k]))
    out.append('    {"%s", new Dictionary<string, string> { %s }},' % (esc(k), ", ".join('{"%s", "%s"}' % (c, esc(v)) for c, v in vals)))
out.append("  };")
out.append("  public static readonly Dictionary<string, string[]> Langs = new Dictionary<string, string[]> {")
for code, vals in langs.items():
    out.append('    {"%s", new string[] {' % code); out += ['      "%s",' % esc(v) for v in vals]; out.append("    }},")
out.append("  };")
out.append('  public static readonly string[][] Names = { new[]{"en","English"}, new[]{"sv","Svenska"}, ' +
           ", ".join('new[]{"%s","%s"}' % (c, i.NAMES.get(c, c)) for c in langs if c != "sv") + " };")
out.append("}")
open("windows/Strings.cs", "w", encoding="utf-8").write("\n".join(out) + "\n")
# ---- macOS: Strings.swift ----
def sw(t): return t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
plat = dict(WIN); plat.update(MAC)
o = ["// Generated by windows/tools/gen_strings.py from the Linux translations – do not edit by hand.", "enum Strings {", "  static let keys: [String] = ["]
o += ['    "%s",' % sw(k) for k in keys] + ["  ]"]
o.append("  static let platform: [String: [String: String]] = [")
for k, vals in plat.items():
    assert len(vals) == len(L), k
    o.append('    "%s": [%s],' % (sw(k), ", ".join('"%s": "%s"' % (c, sw(v)) for c, v in zip(L, vals))))
o.append("  ]")
o.append("  static let langs: [String: [String]] = [")
for code, vals in langs.items():
    o.append('    "%s": [' % code); o += ['      "%s",' % sw(v) for v in vals]; o.append("    ],")
o.append("  ]")
o.append('  static let names: [(String, String)] = [("en", "English"), ("sv", "Svenska"), ' +
         ", ".join('("%s", "%s")' % (c, i.NAMES.get(c, c)) for c in langs if c != "sv") + "]")
o.append("}")
os.makedirs("mac", exist_ok=True)
open("mac/Strings.swift", "w", encoding="utf-8").write("\n".join(o) + "\n")
print("ok", len(keys), "keys,", len(WIN), "windows texts,", list(langs))
