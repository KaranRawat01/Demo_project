(function () {
  const display = document.getElementById("display");
  const clearBtn = document.getElementById("clearBtn");
  const buttons = document.querySelectorAll(".btn");
  const opButtons = document.querySelectorAll('.btn.op[data-action="operator"]');

  let currentValue = "0";
  let previousValue = null;
  let operator = null;
  let shouldResetDisplay = false;
  let lastEquals = false;
  let lastOperand = null;
  let lastOperator = null;

  function formatDisplay(val) {
    if (val === "Error") return "Error";

    const num = parseFloat(val);
    if (!isFinite(num)) return "Error";

    if (val.includes(".") && val.endsWith(".")) {
      return Number(val.slice(0, -1)).toLocaleString("en-US", {
        maximumFractionDigits: 10,
      }) + ".";
    }

    if (val.includes(".")) {
      const parts = val.split(".");
      const intPart = Number(parts[0]).toLocaleString("en-US");
      return intPart + "." + parts[1];
    }

    if (Math.abs(num) >= 1e16) {
      return num.toExponential(5);
    }

    return num.toLocaleString("en-US", { maximumFractionDigits: 10 });
  }

  function updateDisplay() {
    const formatted = formatDisplay(currentValue);
    display.textContent = formatted;

    display.classList.remove("shrink-1", "shrink-2", "shrink-3");
    const len = formatted.replace(/[,.]/g, "").length;
    if (len > 11) display.classList.add("shrink-3");
    else if (len > 9) display.classList.add("shrink-2");
    else if (len > 7) display.classList.add("shrink-1");

    clearBtn.textContent = currentValue === "0" && !previousValue ? "AC" : "C";
  }

  function clearActiveOp() {
    opButtons.forEach((b) => b.classList.remove("active"));
  }

  function setActiveOp(value) {
    clearActiveOp();
    opButtons.forEach((b) => {
      if (b.dataset.value === value) b.classList.add("active");
    });
  }

  function calculate(a, op, b) {
    const x = parseFloat(a);
    const y = parseFloat(b);
    switch (op) {
      case "+": return x + y;
      case "-": return x - y;
      case "*": return x * y;
      case "/": return y === 0 ? "Error" : x / y;
      default: return y;
    }
  }

  function stripTrailingZeros(val) {
    if (val === "Error") return val;
    const num = parseFloat(val);
    if (!isFinite(num)) return "Error";
    const str = String(num);
    if (str.includes("e") || str.includes("E")) return str;
    return str;
  }

  function handleNumber(value) {
    lastEquals = false;

    if (shouldResetDisplay) {
      currentValue = value;
      shouldResetDisplay = false;
    } else {
      if (currentValue === "0" && value !== "0") {
        currentValue = value;
      } else if (currentValue === "0" && value === "0") {
        return;
      } else {
        const rawLen = currentValue.replace(/[^0-9]/g, "").length;
        if (rawLen >= 9) return;
        currentValue += value;
      }
    }
    clearActiveOp();
    updateDisplay();
  }

  function handleDecimal() {
    lastEquals = false;
    if (shouldResetDisplay) {
      currentValue = "0.";
      shouldResetDisplay = false;
    } else if (!currentValue.includes(".")) {
      currentValue += ".";
    }
    clearActiveOp();
    updateDisplay();
  }

  function handleOperator(value) {
    if (operator && !shouldResetDisplay && !lastEquals) {
      const result = calculate(previousValue, operator, currentValue);
      currentValue = stripTrailingZeros(String(result));
      previousValue = currentValue;
    } else {
      previousValue = currentValue;
    }

    operator = value;
    shouldResetDisplay = true;
    lastEquals = false;
    setActiveOp(value);
    updateDisplay();
  }

  function handleEquals() {
    if (lastEquals && lastOperator) {
      const result = calculate(currentValue, lastOperator, lastOperand);
      currentValue = stripTrailingZeros(String(result));
    } else if (operator) {
      lastOperand = currentValue;
      lastOperator = operator;
      const result = calculate(previousValue, operator, currentValue);
      currentValue = stripTrailingZeros(String(result));
      operator = null;
      previousValue = null;
    }

    shouldResetDisplay = true;
    lastEquals = true;
    clearActiveOp();
    updateDisplay();
  }

  function handleClear() {
    if (currentValue !== "0" || shouldResetDisplay) {
      currentValue = "0";
      shouldResetDisplay = false;
    } else {
      previousValue = null;
      operator = null;
      lastEquals = false;
      lastOperand = null;
      lastOperator = null;
    }
    clearActiveOp();
    updateDisplay();
  }

  function handleSign() {
    if (currentValue === "0") return;
    if (currentValue.startsWith("-")) {
      currentValue = currentValue.slice(1);
    } else {
      currentValue = "-" + currentValue;
    }
    updateDisplay();
  }

  function handlePercent() {
    const num = parseFloat(currentValue);
    currentValue = stripTrailingZeros(String(num / 100));
    shouldResetDisplay = true;
    updateDisplay();
  }

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const action = btn.dataset.action;
      const value = btn.dataset.value;

      switch (action) {
        case "number":   handleNumber(value); break;
        case "decimal":  handleDecimal();     break;
        case "operator": handleOperator(value); break;
        case "equals":   handleEquals();       break;
        case "clear":    handleClear();        break;
        case "sign":     handleSign();         break;
        case "percent":  handlePercent();      break;
      }
    });
  });

  document.addEventListener("keydown", (e) => {
    if (e.key >= "0" && e.key <= "9") handleNumber(e.key);
    else if (e.key === ".") handleDecimal();
    else if (e.key === "+") handleOperator("+");
    else if (e.key === "-") handleOperator("-");
    else if (e.key === "*") handleOperator("*");
    else if (e.key === "/") { e.preventDefault(); handleOperator("/"); }
    else if (e.key === "Enter" || e.key === "=") handleEquals();
    else if (e.key === "Escape") handleClear();
    else if (e.key === "%") handlePercent();
  });

  updateDisplay();
})();
