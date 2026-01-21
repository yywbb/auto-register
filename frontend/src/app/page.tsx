"use client";

import { useEffect, useState, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Play, Square, RefreshCw, Copy, Check, Users, Search, Filter } from "lucide-react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

interface Account {
  id: number;
  tool: string;
  email: string;
  password: string;
  status: string;
  created_at: string;
  verified_at: string | null;
}

interface Status {
  running: boolean;
  tool?: string;
  current: number;
  total: number;
  success: number;
  failed: number;
  logs: string[];
}

interface Tool {
  type: string;
  name: string;
  signup_url: string;
}

export default function Home() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [status, setStatus] = useState<Status | null>(null);
  const [tools, setTools] = useState<Tool[]>([]);
  const [selectedTool, setSelectedTool] = useState<string>("windsurf");
  const [count, setCount] = useState(1);
  const [loading, setLoading] = useState(false);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [filterStatus, setFilterStatus] = useState<string>("all");
  const [filterTool, setFilterTool] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");

  const filteredAccounts = accounts.filter((account) => {
    const matchesStatus = filterStatus === "all" || account.status === filterStatus;
    const matchesTool = filterTool === "all" || account.tool === filterTool;
    const matchesSearch = searchQuery === "" || account.email.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesStatus && matchesTool && matchesSearch;
  });

  const fetchAccounts = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/api/accounts`);
      const data = await res.json();
      setAccounts(data.accounts);
    } catch (e) {
      console.error("获取账号失败", e);
    }
  }, []);

  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/api/status`);
      const data = await res.json();
      setStatus(data);
    } catch (e) {
      console.error("获取状态失败", e);
    }
  }, []);

  const fetchTools = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/api/tools`);
      const data = await res.json();
      setTools(data.tools || []);
    } catch (e) {
      console.error("获取工具列表失败", e);
    }
  }, []);

  useEffect(() => {
    fetchAccounts();
    fetchStatus();
    fetchTools();
    const interval = setInterval(() => {
      fetchAccounts();
      fetchStatus();
    }, 3000);
    return () => clearInterval(interval);
  }, [fetchAccounts, fetchStatus, fetchTools]);

  const startRegister = async () => {
    setLoading(true);
    try {
      await fetch(`${API_BASE}/api/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tool: selectedTool, count }),
      });
      fetchStatus();
    } catch (e) {
      console.error("启动注册失败", e);
    }
    setLoading(false);
  };

  const stopRegister = async () => {
    try {
      await fetch(`${API_BASE}/api/register/stop`, { method: "POST" });
      fetchStatus();
    } catch (e) {
      console.error("停止注册失败", e);
    }
  };

  const copyToClipboard = (text: string, id: number) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const getStatusBadge = (s: string) => {
    const variants: Record<string, "default" | "secondary" | "destructive" | "outline"> = {
      verified: "default",
      pending: "secondary",
      failed: "destructive",
      unverified: "outline",
    };
    const labels: Record<string, string> = {
      verified: "已验证",
      pending: "待处理",
      failed: "失败",
      unverified: "未验证",
      no_email: "邮件超时",
      turnstile_failed: "验证失败",
    };
    return <Badge variant={variants[s] || "outline"}>{labels[s] || s}</Badge>;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-950 dark:to-slate-900 p-8">
      <div className="max-w-6xl mx-auto space-y-6">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-cyan-500 bg-clip-text text-transparent">
            Windsurf 自动注册
          </h1>
          <p className="text-muted-foreground mt-2">自动化账号注册管理系统</p>
        </div>

        <div className="grid gap-6 md:grid-cols-3">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">总账号</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold flex items-center gap-2">
                <Users className="h-6 w-6 text-blue-500" />
                {accounts.length}
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">已验证</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-green-500">
                {accounts.filter((a) => a.status === "verified").length}
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">任务状态</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-lg font-semibold">
                {status?.running ? (
                  <span className="text-orange-500">运行中 ({status.current}/{status.total})</span>
                ) : (
                  <span className="text-slate-500">空闲</span>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>注册控制</CardTitle>
            <CardDescription>选择工具并启动自动注册任务</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-4 flex-wrap">
              <select
                value={selectedTool}
                onChange={(e) => setSelectedTool(e.target.value)}
                className="h-9 rounded-md border border-input bg-background px-3 text-sm font-medium"
              >
                {tools.length > 0 ? (
                  tools.map((t) => (
                    <option key={t.type} value={t.type}>{t.name}</option>
                  ))
                ) : (
                  <option value="windsurf">Windsurf</option>
                )}
              </select>
              <Input
                type="number"
                min={1}
                max={100}
                value={count}
                onChange={(e) => setCount(parseInt(e.target.value) || 1)}
                className="w-24"
                placeholder="数量"
              />
              <Button onClick={startRegister} disabled={loading || status?.running} className="gap-2">
                <Play className="h-4 w-4" />
                开始注册
              </Button>
              <Button onClick={stopRegister} variant="destructive" disabled={!status?.running} className="gap-2">
                <Square className="h-4 w-4" />
                停止
              </Button>
              <Button onClick={fetchAccounts} variant="outline" className="gap-2">
                <RefreshCw className="h-4 w-4" />
                刷新
              </Button>
            </div>
            {status?.running && status.logs.length > 0 && (
              <div className="mt-4 p-3 bg-slate-100 dark:bg-slate-800 rounded-lg text-sm max-h-32 overflow-y-auto">
                {status.logs.slice(-5).map((log, i) => (
                  <div key={i} className="text-muted-foreground">{log}</div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>账号列表</CardTitle>
            <CardDescription>已注册账号 (显示 {filteredAccounts.length}/{accounts.length})</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-4 mb-4 flex-wrap">
              <div className="relative flex-1 max-w-sm">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="搜索邮箱..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-9"
                />
              </div>
              <div className="flex items-center gap-2">
                <Filter className="h-4 w-4 text-muted-foreground" />
                <select
                  value={filterTool}
                  onChange={(e) => setFilterTool(e.target.value)}
                  className="h-9 rounded-md border border-input bg-background px-3 text-sm"
                >
                  <option value="all">全部工具</option>
                  {tools.map((t) => (
                    <option key={t.type} value={t.type}>{t.name}</option>
                  ))}
                </select>
                <select
                  value={filterStatus}
                  onChange={(e) => setFilterStatus(e.target.value)}
                  className="h-9 rounded-md border border-input bg-background px-3 text-sm"
                >
                  <option value="all">全部状态</option>
                  <option value="verified">已验证</option>
                  <option value="pending">待处理</option>
                  <option value="unverified">未验证</option>
                  <option value="failed">失败</option>
                </select>
              </div>
            </div>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID</TableHead>
                  <TableHead>工具</TableHead>
                  <TableHead>邮箱</TableHead>
                  <TableHead>密码</TableHead>
                  <TableHead>状态</TableHead>
                  <TableHead>创建时间</TableHead>
                  <TableHead>操作</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredAccounts.map((account) => (
                  <TableRow key={account.id}>
                    <TableCell className="font-mono">{account.id}</TableCell>
                    <TableCell><Badge variant="outline">{account.tool}</Badge></TableCell>
                    <TableCell className="font-mono text-sm">{account.email}</TableCell>
                    <TableCell className="font-mono text-sm">{account.password}</TableCell>
                    <TableCell>{getStatusBadge(account.status)}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {new Date(account.created_at).toLocaleString("zh-CN")}
                    </TableCell>
                    <TableCell>
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => copyToClipboard(`${account.email}\n${account.password}`, account.id)}
                      >
                        {copiedId === account.id ? <Check className="h-4 w-4 text-green-500" /> : <Copy className="h-4 w-4" />}
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
                {filteredAccounts.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={7} className="text-center text-muted-foreground py-8">
                      {accounts.length === 0 ? "暂无账号" : "无匹配结果"}
                    </TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
