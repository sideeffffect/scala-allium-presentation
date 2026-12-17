//> using scala 3.9.0
//> using dep com.lihaoyi::os-lib:0.11.10

// Renders SLIDES.md to out/SLIDES.pdf with Marp; ```mermaid blocks become SVG via mmdc.
//   scala-cli run render-slides.scala             (PDF)
//   scala-cli run render-slides.scala -- --png    (also out/slides/slide.NNN.png, 1920x1080, for the video)
// Needs: Node (npx), Mermaid CLI (`npm i -g @mermaid-js/mermaid-cli`), Chrome or Chromium.

@main def renderSlides(args: String*): Unit =
  val root = os.pwd
  val out = root / "out"
  val work = out / "work"
  os.remove.all(work)
  os.makeDir.all(work)
  if os.exists(root / "images") then os.copy.into(root / "images", work)

  def which(cmd: String): os.Path =
    val r = os.proc("which", cmd).call(check = false, stderr = os.Pipe)
    if r.exitCode == 0 then os.Path(r.out.trim()) else sys.error(s"`$cmd` not found on PATH")

  val chrome = sys.env.get("CHROME_PATH").map(os.Path(_)).filter(os.exists).getOrElse {
    List("/usr/bin/google-chrome-stable", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser")
      .map(os.Path(_))
      .find(os.exists)
      .getOrElse(sys.error("No Chrome/Chromium found; set CHROME_PATH"))
  }
  os.write(work / "puppeteer.json", s"""{ "executablePath": "$chrome", "args": ["--no-sandbox"] }""")

  // 1. Each ```mermaid block -> diagram-N.mmd, replaced by an image reference
  val deck = List.newBuilder[String]
  val block = List.newBuilder[String]
  var n = 0
  var inBlock = false
  for line <- os.read.lines(root / "SLIDES.md") do
    if !inBlock && line.trim == "```mermaid" then
      inBlock = true; n += 1; block.clear()
    else if inBlock && line.trim == "```" then
      inBlock = false
      os.write(work / s"diagram-$n.mmd", block.result().mkString("\n"))
      deck += s"![center](diagram-$n.svg)"
    else if inBlock then block += line
    else deck += line
  os.write(work / "deck.md", deck.result().mkString("\n"))

  // 2. Diagrams -> SVG
  val mmdc = which("mmdc")
  for i <- 1 to n do
    println(s"rendering diagram-$i")
    os.proc(mmdc, "-p", work / "puppeteer.json", "-i", work / s"diagram-$i.mmd", "-o", work / s"diagram-$i.svg", "-b", "transparent")
      .call(cwd = work, stdout = os.Inherit, stderr = os.Inherit)

  // 3. Marp -> PDF
  val pdf = out / "SLIDES.pdf"
  os.proc(which("npx"), "--yes", "@marp-team/marp-cli@latest", work / "deck.md", "--pdf", "--allow-local-files", "--no-stdin", "-o", pdf)
    .call(cwd = work, env = Map("CHROME_PATH" -> chrome.toString), stdout = os.Inherit, stderr = os.Inherit)
  println(s"wrote $pdf")

  // 4. Marp -> one PNG per page (for video/build.py)
  if args.contains("--png") then
    val slides = out / "slides"
    os.remove.all(slides)
    os.makeDir.all(slides)
    os.proc(which("npx"), "--yes", "@marp-team/marp-cli@latest", work / "deck.md", "--images", "png", "--image-scale", "1.5",
        "--allow-local-files", "--no-stdin", "-o", slides / "slide.png")
      .call(cwd = work, env = Map("CHROME_PATH" -> chrome.toString), stdout = os.Inherit, stderr = os.Inherit)
    println(s"wrote ${os.list(slides).size} PNGs to $slides")
