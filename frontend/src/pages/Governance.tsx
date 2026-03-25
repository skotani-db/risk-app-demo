import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Button,
  Chip,
  Alert,
  Stack,
} from '@mui/material';
import {
  AccountTree,
  History,
  Security,
  AccessTime,
} from '@mui/icons-material';

interface TabPanelProps {
  children?: React.Node;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div hidden={value !== index} {...other}>
      {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
    </div>
  );
}

const Governance: React.FC = () => {
  const [tabValue, setTabValue] = useState(0);
  const [timeTravel Timestamp, setTimeTravelTimestamp] = useState('2026-03-25 17:00:00');

  // Mock data
  const lineageData = [
    { source: 'Lakebase trading.trades', target: 'risk_demo.bronze.trades', method: 'Lakehouse Sync CDC', created_by: 'system' },
    { source: 'risk_demo.bronze.trades', target: 'risk_demo.silver.silver_trades', method: 'Lakeflow Pipeline', created_by: 'system' },
    { source: 'risk_demo.silver.silver_trades', target: 'risk_demo.gold.gold_pnl_by_desk', method: 'Lakeflow Pipeline', created_by: 'system' },
    { source: 'risk_demo.gold.gold_pnl_by_desk', target: 'app_read.desk_risk_summary', method: 'JDBC Writeback', created_by: 'system' },
  ];

  const auditLog = [
    { user: 'trader.yamada@firm.com', action: 'SELECT', table: 'gold_pnl_by_desk', time: '14:31:02' },
    { user: 'riskmanager@firm.com', action: 'SELECT', table: 'gold_greeks_enriched', time: '14:28:44' },
    { user: 'trader.tanaka@firm.com', action: 'SELECT', table: 'gold_pnl_by_desk', time: '14:25:11' },
    { user: 'trader.yamada@firm.com', action: 'SELECT', table: 'gold_var_summary', time: '14:22:33' },
  ];

  const historyData = [
    { version: 42, timestamp: '2026-03-25 17:00:00', operation: 'WRITE', user: 'system', records: 12341 },
    { version: 41, timestamp: '2026-03-25 16:55:00', operation: 'WRITE', user: 'system', records: 12298 },
    { version: 40, timestamp: '2026-03-25 16:50:00', operation: 'WRITE', user: 'system', records: 12245 },
  ];

  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 1, fontWeight: 700 }}>
        Governance [SHOWTIME]
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Unity Catalog の自動記録 - ETLコードへの注釈不要
      </Typography>

      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2" sx={{ fontWeight: 600 }}>
          デモポイント: Unity Catalog が自動で記録 — 追加実装ゼロでコンプライアンス要件を満たす
        </Typography>
      </Alert>

      <Card>
        <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
            <Tab icon={<AccountTree />} label="Data Lineage" iconPosition="start" />
            <Tab icon={<Security />} label="Audit Log" iconPosition="start" />
            <Tab icon={<AccessTime />} label="Time Travel" iconPosition="start" />
            <Tab icon={<History />} label="Table History" iconPosition="start" />
          </Tabs>
        </Box>

        {/* Data Lineage Tab */}
        <TabPanel value={tabValue} index={0}>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Data Lineage — このデータはどこから来たか
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              テーブル: risk_demo.gold.gold_pnl_by_desk
            </Typography>

            <Box sx={{ mb: 3, p: 3, bgcolor: 'grey.50', borderRadius: 2 }}>
              <Stack spacing={2}>
                {lineageData.map((item, idx) => (
                  <Box key={idx}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                      <Chip label={item.source} color="primary" />
                      <Typography variant="body2" color="text.secondary">
                        {item.method}
                      </Typography>
                      <Typography variant="body1">→</Typography>
                      <Chip label={item.target} color="secondary" />
                    </Box>
                  </Box>
                ))}
              </Stack>
            </Box>

            <Alert severity="success">
              Unity Catalog が自動記録 — ETLコードへの注釈不要
            </Alert>
          </CardContent>
        </TabPanel>

        {/* Audit Log Tab */}
        <TabPanel value={tabValue} index={1}>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Audit Log — 誰がいつ何を見たか
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              過去1時間のアクセスログ
            </Typography>

            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>User</TableCell>
                    <TableCell>Action</TableCell>
                    <TableCell>Table</TableCell>
                    <TableCell>Time</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {auditLog.map((log, idx) => (
                    <TableRow key={idx} hover>
                      <TableCell>{log.user}</TableCell>
                      <TableCell>
                        <Chip label={log.action} size="small" color="info" />
                      </TableCell>
                      <TableCell>
                        <code>{log.table}</code>
                      </TableCell>
                      <TableCell>{log.time}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>

            <Alert severity="success" sx={{ mt: 3 }}>
              コンプライアンス要件を追加実装ゼロで満たす
            </Alert>
          </CardContent>
        </TabPanel>

        {/* Time Travel Tab */}
        <TabPanel value={tabValue} index={2}>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Time Travel — 過去時点のポジション再現
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              指定した時刻のデータを即座に参照
            </Typography>

            <Box sx={{ mb: 3 }}>
              <TextField
                label="参照時刻"
                value={timeTravelTimestamp}
                onChange={(e) => setTimeTravelTimestamp(e.target.value)}
                fullWidth
                sx={{ mb: 2 }}
              />
              <Button variant="contained" startIcon={<AccessTime />}>
                再現 ▶
              </Button>
            </Box>

            <Alert severity="info" sx={{ mb: 2 }}>
              <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                SELECT * FROM risk_demo.gold.gold_pnl_by_desk<br />
                TIMESTAMP AS OF '{timeTravelTimestamp}'
              </Typography>
            </Alert>

            <Alert severity="success">
              「昨日のEOD時点のポジションを見せて」が SQL 1行で実現<br />
              規制対応（7年間の履歴参照）が追加コストゼロ
            </Alert>
          </CardContent>
        </TabPanel>

        {/* Table History Tab */}
        <TabPanel value={tabValue} index={3}>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Table History — Delta履歴
            </Typography>

            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Version</TableCell>
                    <TableCell>Timestamp</TableCell>
                    <TableCell>Operation</TableCell>
                    <TableCell>User</TableCell>
                    <TableCell align="right">Records</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {historyData.map((h) => (
                    <TableRow key={h.version} hover>
                      <TableCell>{h.version}</TableCell>
                      <TableCell>{h.timestamp}</TableCell>
                      <TableCell>
                        <Chip label={h.operation} size="small" color="primary" />
                      </TableCell>
                      <TableCell>{h.user}</TableCell>
                      <TableCell align="right">{h.records.toLocaleString()}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </TabPanel>
      </Card>
    </Box>
  );
};

export default Governance;
