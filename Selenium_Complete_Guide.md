# Selenium Complete Guide (Java)

*Last updated: 2026-12-24.*
> Covers day-to-day Selenium commands (what each call does, what it sends and what to watch for) and the high-level and low-level design of the Java bindings — for SDET / Senior SDET / Lead SDET roles.

---

## Table of Contents
1. [Command Tree: What You Can Call](#1-command-tree-what-you-can-call)
2. [Start and stop new ChromeDriver(options)](#2-start-and-stop-new-chromedriveroptions)
3. [Page driver.…](#3-page-driver)
4. [navigate() driver.navigate()](#4-navigate-drivernavigate)
5. [switchTo() driver.switchTo()](#5-switchto-driverswitchto)
6. [manage() driver.manage()](#6-manage-drivermanage)
7. [Windows (on driver) driver.…](#7-windows-on-driver-driver)
8. [Find elements driver.findElement(By…)](#8-find-elements-driverfindelementby)
9. [Element actions element.…](#9-element-actions-element)
10. [Element reading element.…](#10-element-reading-element)
11. [Waits new WebDriverWait(driver, Duration.ofSeconds(10))](#11-waits-new-webdriverwaitdriver-durationofseconds10)
12. [Mouse and keyboard new Actions(driver)](#12-mouse-and-keyboard-new-actionsdriver)
13. [Dropdowns new Select(element)](#13-dropdowns-new-selectelement)
14. [JavaScript ((JavascriptExecutor) driver)](#14-javascript-javascriptexecutor-driver)
15. [Screenshots, files, print driver.…](#15-screenshots-files-print-driver)
16. [Exceptions you will meet failure](#16-exceptions-you-will-meet-failure)
17. [High-level design (HLD)](#17-high-level-design-hld)
18. [Low-level design (LLD)](#18-low-level-design-lld)

---

## 1. Command Tree: What You Can Call

```text
Start & stop
├── new ChromeDriver() / FirefoxDriver() / EdgeDriver() / SafariDriver()
├── new RemoteWebDriver(gridUrl, options)
├── options.addArguments("--headless=new")
├── options.setPageLoadStrategy(PageLoadStrategy.EAGER)
├── options.setAcceptInsecureCerts(true)
├── driver.close()
└── driver.quit()

Page
├── driver.get(url)
├── driver.getCurrentUrl()
├── driver.getTitle()
└── driver.getPageSource()

navigate()
├── driver.navigate().to(url)
├── driver.navigate().back()
├── driver.navigate().forward()
└── driver.navigate().refresh()

switchTo()
├── switchTo().frame(int index)
├── switchTo().frame(String nameOrId)
├── switchTo().frame(WebElement el)
├── switchTo().parentFrame()
├── switchTo().defaultContent()
├── switchTo().window(handle)
├── switchTo().newWindow(WindowType.TAB)
├── switchTo().activeElement()
├── switchTo().alert()
├── alert.accept()
├── alert.dismiss()
├── alert.getText()
└── alert.sendKeys("abc")

manage()
├── manage().addCookie(new Cookie("k","v"))
├── manage().getCookies()
├── manage().getCookieNamed("k")
├── manage().deleteCookieNamed("k")
├── manage().deleteCookie(cookie)
├── manage().deleteAllCookies()
├── manage().timeouts().implicitlyWait(d)
├── manage().timeouts().pageLoadTimeout(d)
├── manage().timeouts().scriptTimeout(d)
├── manage().timeouts().getImplicitWaitTimeout()
├── manage().window().maximize()
├── manage().window().minimize()
├── manage().window().fullscreen()
├── manage().window().setSize(new Dimension(390,844))
├── manage().window().getSize() / getPosition()
├── manage().window().setPosition(new Point(0,0))
└── manage().logs().get(LogType.BROWSER)

Windows (on driver)
├── driver.getWindowHandle()
└── driver.getWindowHandles()

Find elements
├── findElement(by)
├── findElements(by)
├── By.id("x")
├── By.name("x")
├── By.className("x")
├── By.cssSelector("[data-testid='x']")
├── By.xpath("//button[.='Save']")
├── By.linkText("x") / partialLinkText("x")
├── By.tagName("x")
└── RelativeLocator.with(By.tagName("input")).below(label)

Element actions
├── el.click()
├── el.sendKeys("text", Keys.ENTER)
├── el.clear()
└── el.submit()

Element reading
├── el.getText()
├── el.getDomProperty("value")
├── el.getDomAttribute("href")
├── el.getAttribute("x")
├── el.getTagName()
├── el.getCssValue("color")
├── el.isDisplayed()
├── el.isEnabled()
├── el.isSelected()
├── el.getRect() / getLocation() / getSize()
├── el.getAriaRole() / getAccessibleName()
└── el.getShadowRoot()

Waits
├── wait.until(ExpectedConditions.visibilityOfElementLocated(by))
├── …elementToBeClickable(by)
├── …presenceOfElementLocated(by)
├── …invisibilityOfElementLocated(by)
├── …textToBePresentInElementLocated(by,"ok")
├── …attributeToBe / attributeContains / domPropertyToBe
├── …numberOfElementsToBe / MoreThan / LessThan
├── …titleIs / titleContains / urlContains / urlMatches
├── …stalenessOf(oldEl)
├── …refreshed(condition)
├── …alertIsPresent() / numberOfWindowsToBe(n) / frameToBeAvailableAndSwitchToIt(by)
├── …and(..) / or(..) / not(..)
├── new FluentWait<>(driver).withTimeout(..).pollingEvery(..).ignoring(..)
└── wait.until(d -> d.findElements(by).size() > 3)

Mouse & keyboard
├── moveToElement(el)
├── click(el) / doubleClick(el) / contextClick(el)
├── clickAndHold(el) … release()
├── dragAndDrop(src, dst) / dragAndDropBy(src, x, y)
├── keyDown(Keys.CONTROL).click(el).keyUp(Keys.CONTROL)
├── sendKeys(Keys.TAB)
├── scrollToElement(el) / scrollByAmount(x,y)
├── moveByOffset(x,y) / moveToLocation(x,y)
└── pause(Duration)

Dropdowns
├── selectByVisibleText("India")
├── selectByContainsVisibleText("Ind")
├── selectByValue("IN") / selectByIndex(2)
├── getOptions() / getFirstSelectedOption() / getAllSelectedOptions()
├── deselectAll() / deselectByValue / Index / VisibleText
└── isMultiple()

JavaScript
├── executeScript("arguments[0].scrollIntoView({block:'center'})", el)
├── executeScript("return document.readyState")
├── executeScript("arguments[0].click()", el)
├── executeScript("localStorage.setItem('k','v')")
├── executeAsyncScript(script)
└── pin(script) then executeScript(key)

Screenshots, files, print
├── ((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE)
├── el.getScreenshotAs(OutputType.BYTES)
├── fileInput.sendKeys("/abs/path/a.pdf")
├── ((RemoteWebDriver) driver).setFileDetector(new LocalFileDetector())
├── ((HasDownloads) driver).getDownloadableFiles() / downloadFile(name, dir)
└── ((PrintsPage) driver).print(new PrintOptions())

Exceptions you will meet
├── NoSuchElementException
├── StaleElementReferenceException
├── ElementClickInterceptedException
├── ElementNotInteractableException
├── TimeoutException
├── NoSuchFrameException / NoSuchWindowException / NoAlertPresentException
├── UnhandledAlertException
└── SessionNotCreatedException
```

---

> The Java snippets assume `driver` is an open `WebDriver` and `wait` is a `WebDriverWait`. Ids and names such as `save` or `pay-frame` are placeholders for your own page. Each block stands on its own. If you also import `java.util.*`, import `org.openqa.selenium.NoSuchElementException` explicitly, or the name is ambiguous.

## 2. Start and stop `new ChromeDriver(options)`

**Flow:** `new ChromeDriver()` → `Selenium Manager finds driver` → `driver process starts` → `new session` → `driver ready`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `new ChromeDriver() / FirefoxDriver() / EdgeDriver() / SafariDriver()` | Local browser session | `POST /session` | Driver binary is resolved automatically |
| `new RemoteWebDriver(gridUrl, options)` | Session on a Grid or cloud provider | `POST /session` | Add setFileDetector(new LocalFileDetector()) for uploads |
| `options.addArguments("--headless=new")` | Browser start flags | `sent inside POST /session` |  |
| `options.setPageLoadStrategy(PageLoadStrategy.EAGER)` | How long get() blocks: NORMAL, EAGER, NONE | `capability` | EAGER returns at DOMContentLoaded |
| `options.setAcceptInsecureCerts(true)` | Accept self-signed TLS | `capability` | Test environments only |
| `driver.close()` | Close the current window/tab | `DELETE /session/{id}/window` | Switch to another handle afterwards |
| `driver.quit()` | End the session and every window | `DELETE /session/{id}` | Always in teardown (@AfterEach / finally) |

```java
// Local session. FirefoxDriver, EdgeDriver and SafariDriver work the same way.
ChromeOptions options = new ChromeOptions();
options.addArguments("--headless=new", "--window-size=1920,1080");
options.setPageLoadStrategy(PageLoadStrategy.EAGER);
options.setAcceptInsecureCerts(true);                 // test environments only

WebDriver local = new ChromeDriver(options);
try {
    local.get("https://example.com");
    local.switchTo().newWindow(WindowType.TAB);
    local.close();                                    // closes this tab only
} finally {
    local.quit();                                     // ends the session
}

// Remote session on a Grid or cloud provider
RemoteWebDriver remote = new RemoteWebDriver(
        URI.create("http://localhost:4444").toURL(), new ChromeOptions());
remote.setFileDetector(new LocalFileDetector());      // uploads from your machine
remote.quit();
```

---

## 3. Page `driver.…`

**Flow:** `driver.get(url)` → `POST /url` → `browser loads` → `returns per pageLoadStrategy`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `driver.get(url)` | Open a URL and wait for load | `POST /url` | SPA content may still be loading: add an explicit wait |
| `driver.getCurrentUrl()` | Current address | `GET /url` |  |
| `driver.getTitle()` | Page title | `GET /title` |  |
| `driver.getPageSource()` | HTML of the current document | `script` | Useful as failure evidence |

```java
driver.get("https://example.com");
String url    = driver.getCurrentUrl();
String title  = driver.getTitle();
String source = driver.getPageSource();               // attach to a failure report

// get() does not wait for content the page renders later
wait.until(ExpectedConditions.visibilityOfElementLocated(By.tagName("h1")));
```

---

## 4. navigate() `driver.navigate()`

**Flow:** `driver.navigate()` → `Navigation` → `history action`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `driver.navigate().to(url)` | Same result as get() | `POST /url` |  |
| `driver.navigate().back()` | Browser Back | `POST /back` | Re-find elements afterwards |
| `driver.navigate().forward()` | Browser Forward | `POST /forward` |  |
| `driver.navigate().refresh()` | Reload | `POST /refresh` | Old WebElements become stale |

```java
String start = driver.getCurrentUrl();
driver.navigate().to(start + "terms");
driver.navigate().back();
driver.navigate().forward();

WebElement old = driver.findElement(By.tagName("body"));
driver.navigate().refresh();
wait.until(ExpectedConditions.stalenessOf(old));      // the old reference is dead
WebElement body = driver.findElement(By.tagName("body"));   // find it again
```

---

## 5. switchTo() `driver.switchTo()`

**Flow:** `driver.switchTo()` → `TargetLocator` → `frame / window / alert` → `commands now act there` → `switch back`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `switchTo().frame(int index)` | Enter a frame by position | `POST /frame` | Fragile if frame order changes |
| `switchTo().frame(String nameOrId)` | Enter a frame by name or id | `find element, then POST /frame` |  |
| `switchTo().frame(WebElement el)` | Enter a frame you located | `POST /frame` | Preferred form |
| `switchTo().parentFrame()` | Up one frame level | `POST /frame/parent` |  |
| `switchTo().defaultContent()` | Back to the top document | `POST /frame (null)` | Do this before touching the main page |
| `switchTo().window(handle)` | Focus another window/tab | `POST /window` | A name also works: Java then tries each window |
| `switchTo().newWindow(WindowType.TAB)` | Open a tab and switch to it | `POST /window/new, then POST /window` | WindowType.WINDOW for a new window |
| `switchTo().activeElement()` | Element that has focus | `GET /element/active` | Handy for tab-order checks |
| `switchTo().alert()` | Handle a JS alert, confirm or prompt | `GET /alert/text` | NoAlertPresentException if none: wait first |
| `alert.accept()` | Press OK | `POST /alert/accept` |  |
| `alert.dismiss()` | Press Cancel | `POST /alert/dismiss` |  |
| `alert.getText()` | Read the message | `GET /alert/text` |  |
| `alert.sendKeys("abc")` | Type into a prompt | `POST /alert/text` | Prompts only |

```java
// Frames: by element (preferred), by name or id, by index
WebElement frame = driver.findElement(By.id("pay-frame"));
driver.switchTo().frame(frame);
driver.findElement(By.name("card")).sendKeys("4111111111111111");
driver.switchTo().parentFrame();                      // one level up
driver.switchTo().frame("pay-frame");
driver.switchTo().defaultContent();                   // back to the top document
driver.switchTo().frame(0);
driver.switchTo().defaultContent();
wait.until(ExpectedConditions.frameToBeAvailableAndSwitchToIt(By.id("pay-frame")));
driver.switchTo().defaultContent();

// A tab opened by a click
String main = driver.getWindowHandle();
driver.findElement(By.linkText("Terms")).click();
wait.until(ExpectedConditions.numberOfWindowsToBe(2));
for (String h : driver.getWindowHandles())
    if (!h.equals(main)) driver.switchTo().window(h);
driver.close();
driver.switchTo().window(main);

// A tab you open yourself
driver.switchTo().newWindow(WindowType.TAB);
driver.close();
driver.switchTo().window(main);

// The focused element
driver.findElement(By.name("email")).click();
WebElement focused = driver.switchTo().activeElement();

// Alert, confirm, prompt
driver.findElement(By.id("alert-btn")).click();
Alert alert = wait.until(ExpectedConditions.alertIsPresent());
String message = alert.getText();
alert.accept();                                       // OK

driver.findElement(By.id("confirm-btn")).click();
driver.switchTo().alert().dismiss();                  // Cancel

driver.findElement(By.id("prompt-btn")).click();
Alert prompt = driver.switchTo().alert();
prompt.sendKeys("abc");
prompt.accept();
```

---

## 6. manage() `driver.manage()`

**Flow:** `driver.manage()` → `Options` → `cookies / timeouts() / window()`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `manage().addCookie(new Cookie("k","v"))` | Add a cookie | `POST /cookie` | Open the domain first; used to skip UI login |
| `manage().getCookies()` | All cookies | `GET /cookie` |  |
| `manage().getCookieNamed("k")` | One cookie, or null | `GET /cookie/{name}` |  |
| `manage().deleteCookieNamed("k")` | Delete by name | `DELETE /cookie/{name}` |  |
| `manage().deleteCookie(cookie)` | Delete by object | `DELETE /cookie/{name}` |  |
| `manage().deleteAllCookies()` | Clear cookies | `DELETE /cookie` |  |
| `manage().timeouts().implicitlyWait(d)` | Retry time for findElement | `POST /timeouts` | Default 0; do not mix with explicit waits |
| `manage().timeouts().pageLoadTimeout(d)` | Max page load | `POST /timeouts` |  |
| `manage().timeouts().scriptTimeout(d)` | Max async script time | `POST /timeouts` |  |
| `manage().timeouts().getImplicitWaitTimeout()` | Read back (also page load, script) | `GET /timeouts` |  |
| `manage().window().maximize()` | Maximize | `POST /window/maximize` |  |
| `manage().window().minimize()` | Minimize | `POST /window/minimize` |  |
| `manage().window().fullscreen()` | Full screen | `POST /window/fullscreen` |  |
| `manage().window().setSize(new Dimension(390,844))` | Resize | `POST /window/rect` | Responsive checks |
| `manage().window().getSize() / getPosition()` | Read geometry | `GET /window/rect` |  |
| `manage().window().setPosition(new Point(0,0))` | Move window | `POST /window/rect` |  |
| `manage().logs().get(LogType.BROWSER)` | Browser console logs (beta) | `POST /se/log` | Chromium-based; not part of W3C |

```java
// Cookies (open the domain first)
driver.manage().addCookie(new Cookie("token", "abc123"));
driver.manage().addCookie(new Cookie("theme", "dark"));
Set<Cookie> all = driver.manage().getCookies();
Cookie token = driver.manage().getCookieNamed("token");     // null if missing
driver.manage().deleteCookieNamed("token");
driver.manage().deleteCookie(driver.manage().getCookieNamed("theme"));
driver.manage().deleteAllCookies();

// Timeouts
driver.manage().timeouts().implicitlyWait(Duration.ZERO);   // keep 0 with explicit waits
driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(30));
driver.manage().timeouts().scriptTimeout(Duration.ofSeconds(15));
Duration implicit = driver.manage().timeouts().getImplicitWaitTimeout();

// Window
driver.manage().window().maximize();
driver.manage().window().minimize();
driver.manage().window().fullscreen();
driver.manage().window().setSize(new Dimension(390, 844));
driver.manage().window().setPosition(new Point(0, 0));
Dimension size = driver.manage().window().getSize();
Point position = driver.manage().window().getPosition();

// Browser console (Chromium)
for (LogEntry entry : driver.manage().logs().get(LogType.BROWSER))
    System.out.println(entry.getLevel() + " " + entry.getMessage());
```

---

## 7. Windows (on driver) `driver.…`

**Flow:** `getWindowHandle()` → `getWindowHandles()` → `pick a handle` → `switchTo().window(h)`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `driver.getWindowHandle()` | Id of the current window | `GET /window` | Save it before opening another |
| `driver.getWindowHandles()` | Ids of all windows | `GET /window/handles` | Do not rely on their order |

```java
String original = driver.getWindowHandle();           // save before opening another
Set<String> before = driver.getWindowHandles();

driver.findElement(By.linkText("Terms")).click();
wait.until(ExpectedConditions.numberOfWindowsToBe(before.size() + 1));

// Pick the new one by difference, not by position
Set<String> opened = new HashSet<>(driver.getWindowHandles());
opened.removeAll(before);
driver.switchTo().window(opened.iterator().next());
driver.close();
driver.switchTo().window(original);
```

---

## 8. Find elements `driver.findElement(By…)`

**Flow:** `findElement(By)` → `By becomes using + value` → `driver searches DOM` → `WebElement (element id)`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `findElement(by)` | First match, else NoSuchElementException | `POST /element` | Also works on a WebElement to search inside it |
| `findElements(by)` | All matches, empty list if none | `POST /elements` | Good for "is it absent?" |
| `By.id("x")` | By id | `sent as CSS` | First choice |
| `By.name("x")` | By name attribute | `sent as CSS` |  |
| `By.className("x")` | Single class | `sent as CSS` | No spaces allowed |
| `By.cssSelector("[data-testid='x']")` | CSS | `css selector` | Fast and readable |
| `By.xpath("//button[.='Save']")` | XPath | `xpath` | For text or walking up the tree |
| `By.linkText("x") / partialLinkText("x")` | Anchor text | `link text` | Links only |
| `By.tagName("x")` | Tag | `tag name` |  |
| `RelativeLocator.with(By.tagName("input")).below(label)` | Position based: above, below, toLeftOf, toRightOf, near, straight* | `script` | Layout dependent |

```java
WebElement first     = driver.findElement(By.id("email"));
List<WebElement> all = driver.findElements(By.className("row"));
boolean absent       = driver.findElements(By.id("spinner")).isEmpty();

driver.findElement(By.name("email"));
driver.findElement(By.cssSelector("[data-testid='total']"));
driver.findElement(By.xpath("//button[.='Save']"));
driver.findElement(By.linkText("Terms"));
driver.findElement(By.partialLinkText("Ter"));
driver.findElement(By.tagName("h1"));

// Search inside an element
WebElement table = driver.findElement(By.id("cart"));
table.findElement(By.cssSelector("tr.row button"));

// Relative locator: the input below a label
WebElement label = driver.findElement(By.id("email-label"));
WebElement field = driver.findElement(RelativeLocator.with(By.tagName("input")).below(label));
```

---

## 9. Element actions `element.…`

**Flow:** `findElement` → `WebElement` → `action` → `command goes through driver.execute` → `browser`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `el.click()` | Click the element centre | `POST /element/{id}/click` | ElementClickInterceptedException = something covers it |
| `el.sendKeys("text", Keys.ENTER)` | Type | `POST /element/{id}/value` | On input type=file, send the file path |
| `el.clear()` | Empty a field | `POST /element/{id}/clear` | Some JS frameworks miss it: Keys.chord(Keys.CONTROL,"a"), Keys.DELETE |
| `el.submit()` | Submit the enclosing form | `script` | Prefer clicking the button |

```java
WebElement email = driver.findElement(By.name("email"));
email.clear();
email.sendKeys("qa@example.com");

// When clear() is ignored by the framework (Keys.COMMAND on macOS)
email.sendKeys(Keys.chord(Keys.CONTROL, "a"), Keys.DELETE);
email.sendKeys("qa@example.com", Keys.TAB);

wait.until(ExpectedConditions.elementToBeClickable(By.id("save"))).click();

// Upload: send the path to the file input
Path file = Files.createTempFile("upload", ".pdf");
driver.findElement(By.cssSelector("input[type='file']")).sendKeys(file.toString());

driver.findElement(By.name("password")).submit();     // submits the form
```

---

## 10. Element reading `element.…`

**Flow:** `WebElement` → `ask browser` → `String / boolean / geometry`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `el.getText()` | Visible text | `GET .../text` | Empty for hidden elements |
| `el.getDomProperty("value")` | Live JS property | `GET .../property/{name}` | Use for typed input values |
| `el.getDomAttribute("href")` | Attribute as written in HTML | `GET .../attribute/{name}` |  |
| `el.getAttribute("x")` | Older mix of property and attribute | `script` | Prefer the two above |
| `el.getTagName()` | Tag name | `GET .../name` |  |
| `el.getCssValue("color")` | Computed CSS | `GET .../css/{prop}` |  |
| `el.isDisplayed()` | Is it visible | `script` |  |
| `el.isEnabled()` | Is it enabled | `GET .../enabled` |  |
| `el.isSelected()` | Checkbox / radio / option state | `GET .../selected` |  |
| `el.getRect() / getLocation() / getSize()` | Position and size | `GET .../rect` |  |
| `el.getAriaRole() / getAccessibleName()` | Accessibility info | `GET .../computedrole, computedlabel` | Accessibility assertions |
| `el.getShadowRoot()` | Search inside shadow DOM | `GET .../shadow` | Use CSS inside; XPath does not work there |

```java
WebElement total = driver.findElement(By.cssSelector("[data-testid='total']"));
String text  = total.getText();                        // visible text
String tag   = total.getTagName();
String color = total.getCssValue("color");

WebElement email = driver.findElement(By.name("email"));
email.sendKeys("qa@example.com");
String typed   = email.getDomProperty("value");        // live value
String written = email.getDomAttribute("value");       // null: not written in the HTML
String mixed   = email.getAttribute("value");          // older mix of the two

boolean shown   = email.isDisplayed();
boolean enabled = email.isEnabled();
boolean checked = driver.findElement(By.id("agree")).isSelected();

Rectangle rect = email.getRect();
Point location = email.getLocation();
Dimension size = email.getSize();

WebElement save = driver.findElement(By.id("save"));
String role = save.getAriaRole();
String name = save.getAccessibleName();

// Shadow DOM: CSS only
SearchContext root = driver.findElement(By.cssSelector("my-widget")).getShadowRoot();
root.findElement(By.cssSelector("button.inner")).click();
```

---

## 11. Waits `new WebDriverWait(driver, Duration.ofSeconds(10))`

**Flow:** `until(condition)` → `try condition` → `not yet: sleep 500 ms` → `retry` → `value or TimeoutException`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `wait.until(ExpectedConditions.visibilityOfElementLocated(by))` | Visible | `polls` | Most common |
| `…elementToBeClickable(by)` | Visible and enabled | `polls` | Does not detect overlays |
| `…presenceOfElementLocated(by)` | In DOM, maybe hidden | `polls` |  |
| `…invisibilityOfElementLocated(by)` | Spinner gone | `polls` |  |
| `…textToBePresentInElementLocated(by,"ok")` | Text appears | `polls` |  |
| `…attributeToBe / attributeContains / domPropertyToBe` | Attribute or property value | `polls` |  |
| `…numberOfElementsToBe / MoreThan / LessThan` | List size | `polls` |  |
| `…titleIs / titleContains / urlContains / urlMatches` | Page identity | `polls` |  |
| `…stalenessOf(oldEl)` | Old DOM replaced | `polls` | After a re-render or reload |
| `…refreshed(condition)` | Retry through stale errors | `polls` |  |
| `…alertIsPresent() / numberOfWindowsToBe(n) / frameToBeAvailableAndSwitchToIt(by)` | Alert, window, frame | `polls` |  |
| `…and(..) / or(..) / not(..)` | Combine conditions | `polls` |  |
| `new FluentWait<>(driver).withTimeout(..).pollingEvery(..).ignoring(..)` | Custom polling and ignored exceptions | `polls` | WebDriverWait is a FluentWait |
| `wait.until(d -> d.findElements(by).size() > 3)` | Own condition as a lambda | `polls` |  |

```java
By save = By.id("save");
By rows = By.cssSelector("tr.row");

// Element state
wait.until(ExpectedConditions.visibilityOfElementLocated(save));
wait.until(ExpectedConditions.elementToBeClickable(save));
wait.until(ExpectedConditions.presenceOfElementLocated(save));
wait.until(ExpectedConditions.invisibilityOfElementLocated(By.id("spinner")));

// Text, attribute, property
wait.until(ExpectedConditions.textToBePresentInElementLocated(By.id("status"), "ok"));
wait.until(ExpectedConditions.attributeToBe(save, "type", "button"));
wait.until(ExpectedConditions.attributeContains(save, "class", "primary"));
wait.until(ExpectedConditions.domPropertyToBe(driver.findElement(save), "disabled", "false"));

// Counts
wait.until(ExpectedConditions.numberOfElementsToBe(rows, 2));
wait.until(ExpectedConditions.numberOfElementsToBeMoreThan(rows, 1));
wait.until(ExpectedConditions.numberOfElementsToBeLessThan(rows, 3));

// Page
wait.until(ExpectedConditions.titleIs("Shop"));
wait.until(ExpectedConditions.titleContains("Sho"));
wait.until(ExpectedConditions.urlContains("http"));
wait.until(ExpectedConditions.urlMatches("^https?://.*"));

// Re-rendered DOM
WebElement old = driver.findElement(save);
driver.navigate().refresh();
wait.until(ExpectedConditions.stalenessOf(old));
wait.until(ExpectedConditions.refreshed(ExpectedConditions.elementToBeClickable(save)));

// Alert (window and frame conditions: see section 5)
driver.findElement(By.id("alert-btn")).click();
wait.until(ExpectedConditions.alertIsPresent()).accept();

// Combine
wait.until(ExpectedConditions.and(
        ExpectedConditions.titleIs("Shop"),
        ExpectedConditions.visibilityOfElementLocated(save)));
wait.until(ExpectedConditions.or(
        ExpectedConditions.titleIs("Other"),
        ExpectedConditions.urlContains("http")));
wait.until(ExpectedConditions.not(ExpectedConditions.titleIs("Other")));

// Custom polling
new FluentWait<>(driver)
        .withTimeout(Duration.ofSeconds(20))
        .pollingEvery(Duration.ofMillis(250))
        .ignoring(NoSuchElementException.class)
        .until(d -> d.findElement(save).isDisplayed());

// Own condition
wait.until(d -> d.findElements(rows).size() > 1);
```

---

## 12. Mouse and keyboard `new Actions(driver)`

**Flow:** `new Actions(driver)` → `chain steps` → `perform()` → `one POST /actions`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `moveToElement(el)` | Hover | `POST /actions` | Menus on hover |
| `click(el) / doubleClick(el) / contextClick(el)` | Left, double, right click | `POST /actions` |  |
| `clickAndHold(el) … release()` | Press and drag | `POST /actions` |  |
| `dragAndDrop(src, dst) / dragAndDropBy(src, x, y)` | Drag and drop | `POST /actions` | HTML5 drag may need a JS workaround |
| `keyDown(Keys.CONTROL).click(el).keyUp(Keys.CONTROL)` | Modifier combinations | `POST /actions` | Keys.COMMAND on macOS |
| `sendKeys(Keys.TAB)` | Keys to the focused element | `POST /actions` |  |
| `scrollToElement(el) / scrollByAmount(x,y)` | Wheel scroll | `POST /actions` |  |
| `moveByOffset(x,y) / moveToLocation(x,y)` | Coordinates | `POST /actions` | Canvas, maps |
| `pause(Duration)` | Pause inside the chain | `POST /actions` |  |

```java
Actions actions    = new Actions(driver);
WebElement menu    = driver.findElement(By.id("menu"));
WebElement subItem = driver.findElement(By.id("sub"));
actions.moveToElement(menu).pause(Duration.ofMillis(200))
       .click(subItem).perform();                     // nothing happens without perform()

WebElement box = driver.findElement(By.id("box"));
WebElement bin = driver.findElement(By.id("bin"));
actions.click(box).doubleClick(box).contextClick(box).perform();
actions.clickAndHold(box).moveToElement(bin).release().perform();
actions.dragAndDrop(box, bin).perform();
actions.dragAndDropBy(box, 20, 10).perform();

// Keyboard
actions.keyDown(Keys.CONTROL).click(box).keyUp(Keys.CONTROL).perform();
actions.sendKeys(Keys.TAB).perform();

// Scroll and coordinates
actions.scrollToElement(driver.findElement(By.id("footer"))).perform();
actions.scrollByAmount(0, -300).perform();
actions.moveToLocation(50, 50).moveByOffset(10, 10).perform();
```

---

## 13. Dropdowns `new Select(element)`

**Flow:** `find <select>` → `new Select(el)` → `selectBy…` → `option clicked`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `selectByVisibleText("India")` | Choose by label | `clicks option` | Only real &lt;select&gt; tags |
| `selectByContainsVisibleText("Ind")` | Partial label | `clicks option` |  |
| `selectByValue("IN") / selectByIndex(2)` | By value or position | `clicks option` |  |
| `getOptions() / getFirstSelectedOption() / getAllSelectedOptions()` | Read options | `find + selected` |  |
| `deselectAll() / deselectByValue / Index / VisibleText` | Unselect | `clicks option` | Multi-select only |
| `isMultiple()` | Multi-select? | `attribute` |  |

```java
Select country = new Select(driver.findElement(By.id("country")));
country.selectByVisibleText("India");
country.selectByContainsVisibleText("Ind");
country.selectByValue("IN");
country.selectByIndex(0);
List<WebElement> options = country.getOptions();
String chosen = country.getFirstSelectedOption().getText();

// Multi-select
Select tags = new Select(driver.findElement(By.id("tags")));
if (tags.isMultiple()) {
    tags.selectByValue("a");
    tags.selectByValue("b");
    List<WebElement> picked = tags.getAllSelectedOptions();
    tags.deselectByValue("a");
    tags.deselectByIndex(1);
    tags.selectByVisibleText("Gamma");
    tags.deselectByVisibleText("Gamma");
    tags.deselectAll();
}
// Custom (div-based) dropdown: click it, wait for the list, click the item.
```

---

## 14. JavaScript `((JavascriptExecutor) driver)`

**Flow:** `cast driver` → `executeScript(script, args)` → `runs in current frame` → `value back to Java`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `executeScript("arguments[0].scrollIntoView({block:'center'})", el)` | Scroll to element | `POST /execute/sync` |  |
| `executeScript("return document.readyState")` | Read page state | `POST /execute/sync` |  |
| `executeScript("arguments[0].click()", el)` | JS click | `POST /execute/sync` | Hides real UI bugs; last resort |
| `executeScript("localStorage.setItem('k','v')")` | Browser storage | `POST /execute/sync` |  |
| `executeAsyncScript(script)` | Wait for a callback | `POST /execute/async` | Bound by scriptTimeout |
| `pin(script) then executeScript(key)` | Reuse a script | `DevTools (CDP)` | Fails if your Selenium release has no DevTools support for your browser version |

```java
JavascriptExecutor js = (JavascriptExecutor) driver;
WebElement save = driver.findElement(By.id("save"));

js.executeScript("arguments[0].scrollIntoView({block:'center'})", save);
String state = (String) js.executeScript("return document.readyState");
js.executeScript("arguments[0].click()", save);       // last resort: skips UI checks
js.executeScript("localStorage.setItem('k','v')");

// Async: call the last argument when finished
Object done = js.executeAsyncScript(
        "const cb = arguments[arguments.length - 1]; setTimeout(() => cb('done'), 100);");

// Pinned script (Chromium: your Selenium release must support your browser's DevTools version)
ScriptKey key = js.pin("return arguments[0] + 1");
Long two = (Long) js.executeScript(key, 1);
js.unpin(key);
```

---

## 15. Screenshots, files, print `driver.…`

**Flow:** `test fails` → `capture` → `save as evidence`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE)` | Window screenshot | `GET /screenshot` | Also BYTES, BASE64 |
| `el.getScreenshotAs(OutputType.BYTES)` | One element | `GET .../screenshot` |  |
| `fileInput.sendKeys("/abs/path/a.pdf")` | Upload | `POST .../value` | Never drive the OS dialog |
| `((RemoteWebDriver) driver).setFileDetector(new LocalFileDetector())` | Upload from your machine to Grid | `POST /se/file` |  |
| `((HasDownloads) driver).getDownloadableFiles() / downloadFile(name, dir)` | Fetch Grid downloads | `/se/files` | Needs se:downloadsEnabled and --enable-managed-downloads |
| `((PrintsPage) driver).print(new PrintOptions())` | Page to PDF | `POST /print` |  |

```java
// Screenshots
File shot = ((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE);
Files.createDirectories(Path.of("target"));
Files.copy(shot.toPath(), Path.of("target/fail.png"), StandardCopyOption.REPLACE_EXISTING);
byte[] one = driver.findElement(By.id("save")).getScreenshotAs(OutputType.BYTES);

// Upload from a local session
Path file = Files.createTempFile("upload", ".pdf");
driver.findElement(By.cssSelector("input[type='file']")).sendKeys(file.toString());

// Page to PDF
Pdf pdf = ((PrintsPage) driver).print(new PrintOptions());
Files.write(Path.of("target/page.pdf"), Base64.getDecoder().decode(pdf.getContent()));

// Grid only: upload from your machine, then fetch a download from the node
ChromeOptions options = new ChromeOptions();
options.setEnableDownloads(true);                     // sets se:downloadsEnabled
RemoteWebDriver remote = new RemoteWebDriver(URI.create("http://localhost:4444").toURL(), options);
try {
    remote.setFileDetector(new LocalFileDetector());
    remote.get(driver.getCurrentUrl());
    remote.findElement(By.cssSelector("input[type='file']")).sendKeys(file.toString());
    remote.findElement(By.linkText("Export")).click();

    HasDownloads downloads = (HasDownloads) remote;
    new WebDriverWait(remote, Duration.ofSeconds(10))
            .until(d -> downloads.getDownloadableFiles().contains("report.csv"));
    downloads.downloadFile("report.csv", Path.of("target"));
} finally {
    remote.quit();
}
```

---

## 16. Exceptions you will meet `failure`

**Flow:** `command fails` → `driver returns W3C error` → `ErrorHandler` → `Java exception`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `NoSuchElementException` | Not found | `-` | Wrong locator, wrong frame or too early |
| `StaleElementReferenceException` | DOM changed after you found it | `-` | Find again |
| `ElementClickInterceptedException` | Another element is on top | `-` | Wait for overlay to go |
| `ElementNotInteractableException` | Hidden or not usable | `-` | Wait for visibility |
| `TimeoutException` | Wait ran out | `-` | Check the condition and locator |
| `NoSuchFrameException / NoSuchWindowException / NoAlertPresentException` | switchTo target missing | `-` | Wait before switching |
| `UnhandledAlertException` | Alert blocked a command | `-` | Handle the alert |
| `SessionNotCreatedException` | Browser did not start | `-` | Version or capability mismatch |

```java
// NoSuchElementException
try { driver.findElement(By.id("missing")); }
catch (NoSuchElementException e) { /* wrong locator, wrong frame, or too early */ }

// StaleElementReferenceException: find it again
WebElement save = driver.findElement(By.id("save"));
driver.navigate().refresh();
try { save.click(); }
catch (StaleElementReferenceException e) { driver.findElement(By.id("save")).click(); }

// ElementClickInterceptedException: wait for the overlay to go
driver.findElement(By.id("show-overlay")).click();
try { driver.findElement(By.id("save")).click(); }
catch (ElementClickInterceptedException e) {
    wait.until(ExpectedConditions.invisibilityOfElementLocated(By.id("overlay")));
    driver.findElement(By.id("save")).click();
}

// ElementNotInteractableException: wait for visibility
try { driver.findElement(By.id("hidden-input")).sendKeys("x"); }
catch (ElementNotInteractableException e) { /* element is hidden */ }

// TimeoutException
try {
    new WebDriverWait(driver, Duration.ofSeconds(1))
            .until(ExpectedConditions.visibilityOfElementLocated(By.id("missing")));
} catch (TimeoutException e) { /* check the condition and locator */ }

// switchTo targets that do not exist
try { driver.switchTo().frame("nope"); }  catch (NoSuchFrameException e)   { }
try { driver.switchTo().window("nope"); } catch (NoSuchWindowException e)  { }
try { driver.switchTo().alert(); }        catch (NoAlertPresentException e) { }

// UnhandledAlertException: an open alert blocks the next command
driver.findElement(By.id("alert-btn")).click();
try { driver.getTitle(); }
catch (UnhandledAlertException e) { /* by default the alert is now dismissed */ }

// SessionNotCreatedException: the browser did not start
ChromeOptions bad = new ChromeOptions();
bad.addArguments("--headless=new", "--user-data-dir=/dev/null/profile");
try { new ChromeDriver(bad).quit(); }
catch (SessionNotCreatedException e) { /* version or capability mismatch */ }
```

---

## 17. High-level design (HLD)

### 17.1 System context

```mermaid
flowchart LR
  T["Test code and framework"] --> B["Language binding<br/>java, py, dotnet, rb, javascript"]
  B -->|"W3C WebDriver over HTTP"| D["Browser driver<br/>chromedriver, geckodriver, safaridriver"]
  B <-->|"BiDi over WebSocket"| D
  D --> W["Browser"]
  SM["Selenium Manager (rust)"] -.->|"resolves driver and browser paths"| B
  B -->|"remote execution"| G["Selenium Grid"]
  G --> D
```

### 17.2 Java client layers

Arrows show how a call travels down the layers. Support is optional: tests can call the API directly.

```mermaid
flowchart TB
  A["API<br/>WebDriver, WebElement, By"] --> S["Support<br/>WebDriverWait, decorators, PageFactory"]
  S --> R["Remote core<br/>RemoteWebDriver, RemoteWebElement, ElementLocation"]
  R --> E["Execution<br/>CommandExecutor, DriverService"]
  E --> C["Protocol<br/>ProtocolHandshake, command and response codecs"]
  C --> H["Transport<br/>HttpClient, ClientConfig"]
```

### 17.3 Grid components and deployment

Standalone mode runs all of these in one process. Distributed mode runs them separately.

```mermaid
flowchart LR
  CL["Client<br/>RemoteWebDriver"] --> RO["Router"]
  RO -->|"new session"| Q["New Session Queue"]
  Q --> DI["Distributor"]
  DI -->|"create session"| N["Node<br/>SessionSlot"]
  DI -->|"store session"| SM[("Session Map")]
  RO -->|"look up session URI"| SM
  RO -->|"proxy later commands"| N
  N --> DR["Driver and browser"]
  EB{{"Event Bus"}} -.- DI
  EB -.- N
  EB -.- SM
```

---

## 18. Low-level design (LLD)

### 18.1 Driver and element hierarchy

RemoteWebDriver also implements HasCapabilities, HasBiDi, HasDownloads, PrintsPage, HasVirtualAuthenticator, HasFederatedCredentialManagement and HasWebExtensions.

```mermaid
classDiagram
  direction TB
  class SearchContext {
    <<interface>>
    +findElement(By)
    +findElements(By)
  }
  class WebDriver {
    <<interface>>
    +get(url)
    +quit()
    +manage()
    +switchTo()
  }
  class WebElement {
    <<interface>>
    +click()
    +sendKeys()
    +getText()
  }
  class JavascriptExecutor {
    <<interface>>
    +executeScript()
  }
  class TakesScreenshot {
    <<interface>>
    +getScreenshotAs()
  }
  class Interactive {
    <<interface>>
    +perform()
  }
  class RemoteWebDriver {
    -CommandExecutor executor
    -SessionId sessionId
    -ElementLocation elementLocation
    -ErrorHandler errorHandler
    #startSession(caps)
    #execute(payload)
  }
  class RemoteWebElement {
    -String id
    -RemoteWebDriver parent
    +click()
    #execute(payload)
  }
  class ChromiumDriver
  class ChromeDriver
  class EdgeDriver
  class FirefoxDriver
  SearchContext <|-- WebDriver
  SearchContext <|-- WebElement
  TakesScreenshot <|-- WebElement
  WebDriver <|.. RemoteWebDriver
  JavascriptExecutor <|.. RemoteWebDriver
  TakesScreenshot <|.. RemoteWebDriver
  Interactive <|.. RemoteWebDriver
  WebElement <|.. RemoteWebElement
  RemoteWebDriver <|-- ChromiumDriver
  ChromiumDriver <|-- ChromeDriver
  ChromiumDriver <|-- EdgeDriver
  RemoteWebDriver <|-- FirefoxDriver
  RemoteWebElement --> RemoteWebDriver : parent
```

### 18.2 Command execution classes

```mermaid
classDiagram
  direction TB
  class CommandExecutor {
    <<interface>>
    +execute(Command) Response
  }
  class HttpCommandExecutor {
    -HttpClient client
    -CommandCodec commandCodec
    -ResponseCodec responseCodec
  }
  class DriverCommandExecutor {
    -DriverService service
  }
  class ChromiumDriverCommandExecutor
  class TracedCommandExecutor
  class DriverService {
    <<abstract>>
    +start()
    +stop()
  }
  class Command {
    SessionId sessionId
    +getName()
    +getParameters()
  }
  class CommandPayload
  class Response
  class ProtocolHandshake {
    +createSession()
  }
  class AbstractHttpCommandCodec {
    <<abstract>>
    +encode(Command) HttpRequest
  }
  class W3CHttpCommandCodec
  class W3CHttpResponseCodec
  class ErrorHandler {
    +throwIfResponseFailed()
  }
  CommandExecutor <|.. HttpCommandExecutor
  CommandExecutor <|.. TracedCommandExecutor
  HttpCommandExecutor <|-- DriverCommandExecutor
  DriverCommandExecutor <|-- ChromiumDriverCommandExecutor
  TracedCommandExecutor o-- CommandExecutor : wraps
  DriverCommandExecutor o-- DriverService
  HttpCommandExecutor ..> ProtocolHandshake : new session
  HttpCommandExecutor --> W3CHttpCommandCodec
  HttpCommandExecutor --> W3CHttpResponseCodec
  AbstractHttpCommandCodec <|-- W3CHttpCommandCodec
  CommandExecutor ..> Command
  CommandExecutor ..> Response
  Command --> CommandPayload : built from
  ErrorHandler ..> Response : checks
```

### 18.3 Locators and waits

```mermaid
classDiagram
  direction TB
  class By {
    <<abstract>>
    +findElement(SearchContext)
  }
  class Remotable {
    <<interface>>
    +getRemoteParameters()
  }
  class PreW3CLocator {
    <<abstract>>
  }
  class BaseW3CLocator {
    <<abstract>>
  }
  class Wait {
    <<interface>>
    +until(Function)
  }
  class FluentWait {
    -Duration timeout
    -Duration interval
    +ignoring()
    +until()
  }
  class WebDriverWait
  By <|-- PreW3CLocator
  By <|-- BaseW3CLocator
  Remotable <|.. PreW3CLocator
  Remotable <|.. BaseW3CLocator
  PreW3CLocator <|-- ById
  PreW3CLocator <|-- ByName
  PreW3CLocator <|-- ByClassName
  BaseW3CLocator <|-- ByCssSelector
  BaseW3CLocator <|-- ByXPath
  BaseW3CLocator <|-- ByTagName
  BaseW3CLocator <|-- ByLinkText
  BaseW3CLocator <|-- ByPartialLinkText
  Wait <|.. FluentWait
  FluentWait <|-- WebDriverWait
```

### 18.4 Sequence: new ChromeDriver()

```mermaid
sequenceDiagram
  autonumber
  participant T as Test
  participant CD as ChromeDriver
  participant DF as DriverFinder
  participant R as RemoteWebDriver
  participant X as DriverCommandExecutor
  participant S as DriverService
  participant PH as ProtocolHandshake
  participant D as chromedriver
  T->>CD: new ChromeDriver(options)
  CD->>DF: getDriverPath()
  Note over DF: Selenium Manager is used when needed
  DF-->>CD: driver and browser paths
  CD->>X: new ChromeDriverCommandExecutor(service)
  CD->>R: super(executor, options)
  R->>R: startSession(capabilities)
  R->>X: execute(NEW_SESSION)
  X->>S: start()
  S->>D: launch process, wait until available
  X->>PH: createSession(client, command)
  PH->>D: POST /session
  D-->>PH: sessionId and capabilities
  PH-->>X: dialect, which supplies both codecs
  X-->>R: Response
  R-->>CD: sessionId stored, BiDi set up
  CD-->>T: driver (CDP, casting and permissions added)
```

### 18.5 Sequence: findElement(By.id) then click()

isDisplayed() differs: the W3C codec turns it into a script that runs a JavaScript atom.

```mermaid
sequenceDiagram
  autonumber
  participant T as Test
  participant R as RemoteWebDriver
  participant L as ElementLocation
  participant X as HttpCommandExecutor
  participant C as W3C codecs
  participant D as Driver
  T->>R: findElement(By.id("pay"))
  R->>L: findElement(this, FIND_ELEMENT, locator)
  L->>R: execute(CommandPayload)
  R->>X: execute(Command)
  X->>C: encode(command)
  Note over C: id is rewritten to CSS #pay
  X->>D: POST /session/{id}/element
  D-->>X: element reference
  X->>C: decode(httpResponse)
  X-->>R: Response
  R->>R: JsonToWebElementConverter creates RemoteWebElement
  R->>R: ErrorHandler.throwIfResponseFailed
  R-->>L: Response
  L-->>T: WebElement (locator recorded)
  participant E as RemoteWebElement
  T->>E: click()
  E->>R: execute(CLICK_ELEMENT)
  R->>X: execute(Command)
  X->>D: POST /session/{id}/element/{elementId}/click
  D-->>T: success, or an exception raised by ErrorHandler
```

### 18.6 ElementLocation: how a locator is resolved

```mermaid
flowchart TD
  A["findElement(locator)"] --> B{"Finder cached for this locator class?"}
  B -->|yes| U["Use cached finder"]
  B -->|no| C{"Is it By.Remotable?"}
  C -->|yes| D["REMOTE: send using and value to the driver"]
  D -->|"success or NoSuchElement"| E["Cache REMOTE"]
  D -->|InvalidArgumentException| F["CONTEXT: call locator.findElement(context)"]
  C -->|no| F
  F --> G["Cache CONTEXT"]
```

### 18.7 WebDriverWait.until loop

```mermaid
flowchart TD
  A["until(condition)"] --> B["apply condition"]
  B --> C{"Result non-null and not false?"}
  C -->|yes| R["return value"]
  C -->|"no, or ignored exception"| D{"Timed out?"}
  B -->|"other exception"| X["rethrow"]
  D -->|yes| T["throw TimeoutException"]
  D -->|no| S["sleep for interval"]
  S --> B
```

### 18.8 quit() and failure handling

```mermaid
flowchart TD
  Q["quit()"] --> N{"sessionId null?"}
  N -->|yes| Z["do nothing"]
  N -->|no| C["close DevTools and BiDi"]
  C --> E["execute QUIT"]
  E --> F["finally: clear sessionId, close executor"]
  X["executor.execute throws"] --> K{"NEW_SESSION?"}
  K -->|yes| S["SessionNotCreatedException"]
  K -->|no| W{"Already a WebDriverException?"}
  W -->|yes| P["rethrow with session details"]
  W -->|no| U["UnreachableBrowserException"]
```

### 18.9 Interface reference

| Interface | Responsibility | Main implementation |
|---|---|---|
| SearchContext | Find elements | RemoteWebDriver, RemoteWebElement, ShadowRoot |
| WebDriver | Browser session control | RemoteWebDriver |
| WebElement | Element interaction | RemoteWebElement |
| CommandExecutor | Send a Command, return a Response | HttpCommandExecutor |
| JavascriptExecutor | Run scripts | RemoteWebDriver |
| By.Remotable | Locator the driver can resolve itself | Built-in By classes |
| Wait | Repeat until a condition passes | FluentWait |

### 18.10 Class reference (paths under java/src/org/openqa/selenium)

| Class | Path | Responsibility |
|---|---|---|
| RemoteWebDriver | remote/ | Session lifecycle and command dispatch |
| RemoteWebElement | remote/ | Element commands, sent through the parent driver |
| ElementLocation | remote/ | Chooses and caches the find strategy |
| ChromiumDriver | chromium/ | Shared Chrome and Edge features |
| ChromeDriver | chrome/ | Local Chrome session |
| HttpCommandExecutor | remote/ | Encode, send, decode |
| DriverCommandExecutor | remote/service/ | Starts and stops the local driver process |
| DriverService | remote/service/ | Driver process management |
| ProtocolHandshake | remote/ | Creates the session |
| W3CHttpCommandCodec | remote/codec/w3c/ | Command to HTTP request |
| ErrorHandler | remote/ | Turns error responses into Java exceptions |
| By | By.java | Locator definitions |
| FluentWait, WebDriverWait | support/ui/ | Polling waits |
| Router | grid/router/ | Grid entry point |
| LocalDistributor | grid/distributor/local/ | Assigns new sessions to Nodes |
| LocalNode, SessionSlot | grid/node/local/ | Runs sessions |
