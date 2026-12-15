import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  Box,
  Typography,
  Tabs,
  Tab,
  TextField,
  MenuItem,
  Button,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Chip,
  LinearProgress,
  ToggleButton,
  ToggleButtonGroup,
  Alert,
  Skeleton,
} from "@mui/material";
import { LineChart } from "@mui/x-charts/LineChart";
import { BarChart } from "@mui/x-charts/BarChart";
import { motion } from "framer-motion";
import { useApi, Series, Alert as Warn, Compare, Model, Options } from "./api";
import Tilt from "./Tilt";
import Logo from "./Logo";
import Gallery from "./Gallery";


const G = "#059669";
const theme = createTheme({
  palette: {
    primary: { main: G },
    warning: { main: "#f59e0b" },
    background: { default: "#f4fbf7" },
    text: { primary: "#052e1f" },
  },
  shape: { borderRadius: 14 },
  typography: {
    fontFamily: "'Plus Jakarta Sans',system-ui,'Segoe UI',sans-serif",
    button: { textTransform: "none", fontWeight: 700 },
  },
});
const Big = ({ v }: { v: string }) => (
  <Typography variant="h4" fontWeight={800}>
    {v}
  </Typography>
);
const Label = ({ t }: { t: string }) => (
  <Typography variant="overline" color="text.secondary">
    {t}
  </Typography>
);
const Grid = ({
  min = 210,
  children,
}: {
  min?: number;
  children: React.ReactNode;
}) => (
  <Box
    sx={{
      display: "grid",
      gap: 2,
      mb: 2,
      gridTemplateColumns: `repeat(auto-fit,minmax(min(${min}px,100%),1fr))`,
    }}
  >
    {children}
  </Box>
);
const Wait = () => <Skeleton variant="rounded" height={260} />;

function App() {
  const [tick, setTick] = useState(0),
    [crop, setCrop] = useState(""),
    [mkt, setMkt] = useState(""),
    [days, setDays] = useState(90),
    [tab, setTab] = useState(0);
  const opt = useApi<Options>("/options", tick),
    c = crop || opt.data?.crops[0] || "",
    m = mkt || opt.data?.markets[0] || "";
  const q = `crop=${encodeURIComponent(c)}`,
    ready = !!c && !!m;
  const ser = useApi<Series>(
    ready ? `/series?${q}&market=${encodeURIComponent(m)}&days=${days}` : null,
    tick,
  );
  const cmp = useApi<Compare[]>(
    ready ? `/compare?${q}&days=${days}` : null,
    tick,
  );
  const alerts = useApi<Warn[]>("/alerts", tick),
    model = useApi<Model>("/model", tick),
    pics = useApi<string[]>("/gallery", tick);
  const err = opt.error || ser.error || cmp.error || alerts.error;
  const s = ser.data,
    l = s?.latest,
    risk = l ? Math.round(l.risk * 100) : 0;
  const pick = (
    label: string,
    val: string,
    set: (v: string) => void,
    items: string[],
  ) => (
    <TextField
      select
      size="small"
      label={label}
      value={val}
      onChange={(e) => set(e.target.value)}
      sx={{ minWidth: 150, bgcolor: "#fff" }}
    >
      {items.map((o) => (
        <MenuItem key={o} value={o}>
          {o}
        </MenuItem>
      ))}
    </TextField>
  );
  return (
    <Box sx={{ maxWidth: 1200, mx: "auto", p: { xs: 2, md: 3 } }}>
      <Box sx={{ display: "flex", alignItems: "center", gap: 1.5, mb: 2 }}>
        <Logo />
        <Box flex={1}>
          <Typography variant="h5" fontWeight={800}>
            BhavKavach
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Shield your harvest from price shocks
          </Typography>
        </Box>
        <Button variant="contained" href="/api/dataset.csv">
          Download data
        </Button>
      </Box>
      <motion.div
        animate={{ backgroundPosition: ["0% 50%", "100% 50%", "0% 50%"] }}
        transition={{ duration: 12, repeat: Infinity }}
        style={{
          background: "linear-gradient(120deg,#052e1f,#059669,#34d399,#047857)",
          backgroundSize: "250% 250%",
          borderRadius: 24,
          padding: "28px 32px",
          color: "#fff",
          marginBottom: 16,
        }}
      >
        <Chip
          label="Demo · synthetic data"
          size="small"
          sx={{ bgcolor: "#ffffff30", color: "#fff" }}
        />
        <Typography
          variant="h3"
          fontWeight={800}
          sx={{ fontSize: { xs: 30, md: 44 }, mt: 1 }}
        >
          Know the crash before the mandi does.
        </Typography>
        <Typography>
          {c} · {m}
          {l ? ` · latest ₹${l.price} per quintal` : ""}
        </Typography>
      </motion.div>
      {err && (
        <Alert
          severity="error"
          sx={{ mb: 2 }}
          action={
            <Button color="inherit" onClick={() => setTick((t) => t + 1)}>
              Retry
            </Button>
          }
        >
          {err}
        </Alert>
      )}
      <Box sx={{ display: "flex", gap: 1.5, flexWrap: "wrap", mb: 2 }}>
        {pick("Crop", c, setCrop, opt.data?.crops ?? [])}
        {pick("Mandi", m, setMkt, opt.data?.markets ?? [])}
        <ToggleButtonGroup
          size="small"
          exclusive
          color="primary"
          value={days}
          onChange={(_: unknown, x: number | null) => {
            if (x) setDays(x);
          }}
        >
          {[30, 90, 180].map((d) => (
            <ToggleButton key={d} value={d}>
              {d} days
            </ToggleButton>
          ))}
        </ToggleButtonGroup>
      </Box>
      <Tabs
        value={tab}
        onChange={(_, x: number) => setTab(x)}
        variant="scrollable"
        sx={{ mb: 2 }}
      >
        {[
          "Overview",
          "Mandi compare",
          "Price alerts",
          "Model report",
          "Gallery",
          "Power BI",
        ].map((t) => (
          <Tab key={t} label={t} />
        ))}
      </Tabs>
      {tab === 0 && (
        <>
          <Grid>
            {l ? (
              <>
                <Tilt>
                  <Label t="Latest price" />
                  <Big v={"₹" + l.price} />
                </Tilt>
                <Tilt delay={0.08}>
                  <Label t="7-day forecast" />
                  <Big v={"₹" + l.forecast} />
                </Tilt>
                <Tilt delay={0.16}>
                  <Label t="Shock risk" />
                  <Big v={risk + "%"} />
                  <LinearProgress
                    variant="determinate"
                    value={risk}
                    color={risk >= 50 ? "warning" : "primary"}
                    sx={{ height: 8, borderRadius: 4 }}
                  />
                </Tilt>
                <Tilt delay={0.24}>
                  <Label t="Signal" />
                  <Big v={risk >= 50 ? "⚠️ Watch" : "✅ Calm"} />
                </Tilt>
              </>
            ) : (
              [0, 1, 2, 3].map((i) => <Wait key={i} />)
            )}
          </Grid>
          <Tilt depth={6}>
            <Label t="Price trend (dots = unusual days)" />
            {s ? (
              <LineChart
                height={340}
                xAxis={[{ scaleType: "point", data: s.dates }]}
                series={[
                  {
                    data: s.price,
                    label: "Price ₹",
                    color: G,
                    area: true,
                    showMark: false,
                  },
                  {
                    data: s.price.map((p, i) => (s.anomaly[i] ? p : null)),
                    label: "Unusual day",
                    color: "#f59e0b",
                    showMark: true,
                  },
                ]}
              />
            ) : (
              <Wait />
            )}
          </Tilt>
        </>
      )}
      {tab === 1 && (
        <Grid min={420}>
          {[
            ["Average price ₹", "price", G],
            ["Latest shock risk %", "risk", "#f59e0b"],
          ].map(([t, k, col]) => (
            <Tilt key={t} depth={6}>
              <Label t={t} />
              {cmp.data ? (
                <BarChart
                  height={340}
                  xAxis={[
                    { scaleType: "band", data: cmp.data.map((x) => x.market) },
                  ]}
                  series={[
                    {
                      data: cmp.data.map((x) =>
                        k === "risk" ? Math.round(x.risk * 100) : x.price,
                      ),
                      color: col,
                    },
                  ]}
                />
              ) : (
                <Wait />
              )}
            </Tilt>
          ))}
        </Grid>
      )}
      {tab === 2 && (
        <Tilt depth={4}>
          <Label t="Mandis ranked by risk" />
          <Box sx={{ overflowX: "auto" }}>
            <Table>
              <TableHead>
                <TableRow>
                  {["Crop", "Mandi", "Price", "Forecast", "Risk"].map((h) => (
                    <TableCell key={h}>{h}</TableCell>
                  ))}
                </TableRow>
              </TableHead>
              <TableBody>
                {(alerts.data ?? []).map((a) => (
                  <TableRow key={a.crop + a.market} hover>
                    <TableCell>{a.crop}</TableCell>
                    <TableCell>{a.market}</TableCell>
                    <TableCell>₹{a.price}</TableCell>
                    <TableCell>₹{a.forecast}</TableCell>
                    <TableCell>
                      <Chip
                        size="small"
                        color={a.risk >= 0.5 ? "warning" : "primary"}
                        label={Math.round(a.risk * 100) + "%"}
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Box>
        </Tilt>
      )}
      {tab === 3 &&
        (model.data ? (
          <>
            <Grid min={170}>
              {Object.entries(model.data.metrics).map(([k, v], i) => (
                <Tilt key={k} delay={i * 0.05}>
                  <Label t={k} />
                  <Big v={String(v)} />
                </Tilt>
              ))}
            </Grid>
            <Tilt depth={4}>
              <Label t="What drives the risk model" />
              <BarChart
                height={320}
                layout="horizontal"
                margin={{ left: 110 }}
                yAxis={[
                  {
                    scaleType: "band",
                    data: Object.keys(model.data.importance),
                  },
                ]}
                series={[
                  { data: Object.values(model.data.importance), color: G },
                ]}
              />
            </Tilt>
          </>
        ) : (
          <Wait />
        ))}
      {tab === 4 && <Gallery photos={pics.data ?? []} />}
      {tab === 5 && (
        <Tilt depth={4}>
          <Label t="Power BI version of this dashboard" />
          <Box
            component="img"
            src="/api/powerbi-preview.png"
            alt="Power BI dashboard design preview"
            sx={{ width: "100%", borderRadius: 2, my: 2 }}
          />
          <Button variant="contained" href="/api/powerbi.zip">
            Download Power BI project
          </Button>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Unzip, open BhavKavach.pbip in Power BI Desktop, then click Refresh
            now.
          </Typography>
        </Tilt>
      )}
    </Box>
  );
}
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <App />
    </ThemeProvider>
  </StrictMode>,
);
